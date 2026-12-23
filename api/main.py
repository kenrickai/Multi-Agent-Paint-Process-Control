from pathlib import Path
from typing import Optional

from fastapi import FastAPI, File, HTTPException, Query, UploadFile
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

from agent.mirror_qc_agent import run_multi_agent_analysis, scan_coa_document
from api.analytics import (
    evaluate_batch_alerts,
    evaluate_line_alerts,
    evaluate_process_control,
    evaluate_qc_alerts,
    get_batch_comparison,
    get_pattern_analysis,
    get_shift_summary,
    get_weekly_trial_scorecard,
    iso_week_code,
    seed_demo_data,
)
from api.bigquery_client import get_recent_telemetry, insert_telemetry
from api.database import (
    clear_all_data,
    get_settings,
    init_db,
    insert_line_check,
    insert_paint_batch,
    insert_process_control,
    insert_qc_log,
    insert_solved_case,
    list_coas,
    list_line_checks,
    list_paint_batches,
    list_process_control,
    list_qc_logs,
    list_solved_cases,
    update_settings,
    upsert_coa,
)
from api.schemas import (
    AskRequest,
    CoaCreate,
    LineCheckCreate,
    PaintBatchCreate,
    ProcessControlCreate,
    QcLogCreate,
    SettingsUpdate,
    SolvedCaseCreate,
    TelemetryPayload,
)

BASE_DIR = Path(__file__).resolve().parent.parent
WEB_DIR = BASE_DIR / "web"
FORMS_DIR = BASE_DIR / "forms"

init_db()

app = FastAPI(title="Mirror Line QC Agent API", version="0.2.0")

if WEB_DIR.exists():
    app.mount("/static", StaticFiles(directory=str(WEB_DIR)), name="static")
if FORMS_DIR.exists():
    app.mount("/forms", StaticFiles(directory=str(FORMS_DIR)), name="forms")


def evaluate_alerts(payload: TelemetryPayload) -> list[str]:
    m = payload.metrics
    alerts = []

    if m.ambient_temp_c is not None and m.ambient_temp_c > 38 and m.nk_viscosity_sec is not None and m.nk_viscosity_sec < 25:
        alerts.append("ALERT: Paint over-diluted for high booth temp (>38°C, NK < 25s). Blend in un-thinned AL-956.")

    if m.paint_batch_kg is not None and m.xylene_added_l is not None:
        if 120 <= m.paint_batch_kg <= 140 and m.xylene_added_l > 15.5:
            alerts.append("ALERT: Double-dilution risk on 130 kg split batch (Xylene > 15.5 L). Target is 11-12.5 L at 38-40°C.")
        elif 75 <= m.paint_batch_kg <= 85 and m.xylene_added_l > 9.5:
            alerts.append("ALERT: Over-dilution risk on 80 kg top-up batch (Xylene > 9.5 L). Target is 6.8-7.7 L at 38-40°C.")

    if m.pre_paint_pinpoints is not None and m.pre_paint_pinpoints > 0:
        alerts.append(
            f"UPSTREAM ALERT: {m.pre_paint_pinpoints} pre-paint pinpoint(s) detected before Pisau Cat. "
            "Do NOT adjust paint; inspect washer final rinse, air knives, and sputtering exit rollers."
        )

    if m.oven_chamber4_temp_c is not None and m.oven_chamber4_temp_c > 72:
        alerts.append("ALERT: Oven Chamber 4 exceeds 70°C target; risk of forward heat draft into booth.")

    crater_total = (m.qty_d or 0) + (m.qty_e or 0)
    if crater_total > 10:
        alerts.append(
            f"CRATER SPIKE ALERT: {crater_total} crater defect(s) (D={m.qty_d or 0}, E={m.qty_e or 0}) > 10/hr trigger. "
            "Check pre-paint pinpoints before Pisau Cat, Bak Cat NK-2 viscosity, and Xylene dosing/type (B vs L)."
        )

    if m.target_nk_sec is not None and m.nk_viscosity_sec is not None:
        drift = m.nk_viscosity_sec - m.target_nk_sec
        if abs(drift) > 1.0:
            alerts.append(
                f"NK DRIFT ALERT: Actual NK-2 ({m.nk_viscosity_sec:.2f}s) drifts {drift:+.2f}s from weekly target "
                f"({m.target_nk_sec:.2f}s; tolerance ±1.0s). Also verify SOP-PRD-AL956-002 limits."
            )

    if m.xylene_type and m.xylene_type.strip().upper() == "L" and (crater_total > 0 or (m.xylene_added_l or 0) > 0):
        alerts.append(
            "XYLENE QUALITY CAUTION: Reused/old Xylene (L) used. Moisture or oil contamination can trigger D/E craters; "
            "verify with fresh Xylene (B) if craters persist."
        )

    return alerts


@app.get("/")
def serve_home():
    index_path = WEB_DIR / "index.html"
    if index_path.exists():
        return FileResponse(str(index_path))
    return {"status": "ok", "message": "Mirror QC Agent API running. Open /docs."}


@app.get("/health")
def health():
    return {"status": "ok", "service": "mirror-qc-agent", "version": "0.2.0"}


# --- Legacy & IoT Telemetry endpoints (backwards compatible) ---
@app.post("/telemetry")
def ingest_telemetry(payload: TelemetryPayload):
    alerts = evaluate_alerts(payload)
    record = payload.model_dump()
    record["alerts"] = alerts
    destination = insert_telemetry(record)
    return {
        "status": "ingested",
        "destination": destination,
        "alerts": alerts,
    }


@app.post("/ask")
def ask_agent(req: AskRequest):
    recent = get_recent_telemetry(limit=10)
    analytics_context = {
        "shift_summary": get_shift_summary(prod_date=req.prod_date, shift=req.shift),
        "weekly_trials": get_weekly_trial_scorecard(),
        "patterns": get_pattern_analysis(),
        "batch_comparison": get_batch_comparison(),
        "solved_cases": list_solved_cases(limit=20),
    }
    return run_multi_agent_analysis(req.question, recent, analytics_context=analytics_context)


# --- Settings ---
@app.get("/api/settings")
def api_get_settings():
    return get_settings()


@app.put("/api/settings")
def api_update_settings(patch: SettingsUpdate):
    data = {k: v for k, v in patch.model_dump().items() if v is not None}
    return update_settings(data)


# --- FRM-PM-01: Paint Batches ---
@app.post("/api/batches")
def api_create_batch(batch: PaintBatchCreate):
    settings = get_settings()
    data = batch.model_dump()
    data["week_code"] = iso_week_code(data["prod_date"])
    if data.get("target_nk_sec") is None:
        data["target_nk_sec"] = settings["weekly_target_nk_sec"]
    data["alerts"] = evaluate_batch_alerts(data)
    data["status"] = "ALERT" if data["alerts"] else "OK"
    saved = insert_paint_batch(data)
    update_settings({"active_kode_adonan": data["kode_adonan"]})
    return saved


@app.get("/api/batches")
def api_list_batches(prod_date: Optional[str] = Query(None), shift: Optional[str] = Query(None)):
    return list_paint_batches(prod_date=prod_date, shift=shift)


# --- FRM-PM-03: Hourly Paint Line Checks ---
@app.post("/api/line-checks")
def api_create_line_check(item: LineCheckCreate):
    settings = get_settings()
    data = item.model_dump()
    data["week_code"] = iso_week_code(data["prod_date"])
    if data.get("target_nk_sec") is None:
        data["target_nk_sec"] = settings["weekly_target_nk_sec"]
    if not data.get("kode_adonan"):
        data["kode_adonan"] = settings.get("active_kode_adonan") or ""
    pails = data.get("pails_loaded_tong")
    data["liters_loaded_tong"] = round(float(pails) * float(settings["pail_liters"]), 1) if pails is not None else None
    data["alerts"] = evaluate_line_alerts(data, settings)
    saved = insert_line_check(data)
    if data.get("kode_adonan"):
        update_settings({"active_kode_adonan": data["kode_adonan"]})
    return saved


@app.get("/api/line-checks")
def api_list_line_checks(prod_date: Optional[str] = Query(None), shift: Optional[str] = Query(None)):
    return list_line_checks(prod_date=prod_date, shift=shift)


# --- FRM-QCC-04: QC Hourly Logs ---
@app.post("/api/qc-logs")
def api_create_qc_log(item: QcLogCreate):
    settings = get_settings()
    data = item.model_dump()
    data["week_code"] = iso_week_code(data["prod_date"])
    if not data.get("kode_adonan"):
        data["kode_adonan"] = settings.get("active_kode_adonan") or ""
    data["qty_total"] = (
        int(data.get("qty_a") or 0)
        + int(data.get("qty_b") or 0)
        + int(data.get("qty_c") or 0)
        + int(data.get("qty_d") or 0)
        + int(data.get("qty_e") or 0)
        + int(data.get("qty_pecah") or 0)
    )
    data["alerts"] = evaluate_qc_alerts(data)
    return insert_qc_log(data)


@app.get("/api/qc-logs")
def api_list_qc_logs(prod_date: Optional[str] = Query(None), shift: Optional[str] = Query(None)):
    return list_qc_logs(prod_date=prod_date, shift=shift)


# --- FORM PROCESS CONTROL (6 Stations) ---
@app.post("/api/process-control")
def api_create_process_control(item: ProcessControlCreate):
    data = item.model_dump()
    data["week_code"] = iso_week_code(data["prod_date"])
    data["station"] = data["station"].strip().upper()
    data["out_of_spec"] = evaluate_process_control(data["station"], data["metrics"])
    return insert_process_control(data)


@app.get("/api/process-control")
def api_list_process_control(
    prod_date: Optional[str] = Query(None),
    shift: Optional[str] = Query(None),
    station: Optional[str] = Query(None),
):
    return list_process_control(prod_date=prod_date, shift=shift, station=station)


# --- Analytics & Weekly Scorecard ---
@app.get("/api/analytics/summary")
def api_analytics_summary(prod_date: Optional[str] = Query(None), shift: Optional[str] = Query(None)):
    return get_shift_summary(prod_date=prod_date, shift=shift)


@app.get("/api/analytics/weekly-trials")
def api_analytics_weekly_trials():
    return get_weekly_trial_scorecard()


@app.get("/api/analytics/patterns")
def api_analytics_patterns():
    return get_pattern_analysis()


@app.get("/api/analytics/batch-comparison")
def api_analytics_batch_comparison():
    return get_batch_comparison()


# --- Raw Material CoA Library & PDF/Photo Scanner ---
@app.get("/api/coas")
def api_list_coas(material_type: Optional[str] = Query(None)):
    return list_coas(material_type=material_type)


@app.post("/api/coas")
def api_upsert_coa(item: CoaCreate):
    return upsert_coa(item.model_dump())


@app.post("/api/coas/scan")
async def api_scan_coa(file: UploadFile = File(...)):
    file_bytes = await file.read()
    try:
        return scan_coa_document(file_bytes, file.content_type or "", file.filename or "")
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))


# --- Solved-Case Memory ---
@app.get("/api/cases")
def api_list_cases(symptom: Optional[str] = Query(None)):
    return list_solved_cases(symptom_category=symptom)


@app.post("/api/cases")
def api_create_case(item: SolvedCaseCreate):
    return insert_solved_case(item.model_dump())


# --- Demo Utilities ---
@app.post("/api/demo/seed")
def api_demo_seed():
    return seed_demo_data()


@app.post("/api/demo/reset")
def api_demo_reset():
    clear_all_data()
    return {"status": "reset", "message": "Semua data operasional berhasil dikosongkan."}
