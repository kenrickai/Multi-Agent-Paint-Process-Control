import json
import os
import sqlite3
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, List, Optional

BASE_DIR = Path(__file__).resolve().parent.parent
DEFAULT_DB_PATH = BASE_DIR / "data" / "mirror_qc.db"

LEGACY_DEFAULT_SKUS = ["C2 4820", "C2 4836", "C2 4824", "C4 7248"]
OFFICIAL_SKU_PRESETS = [
    "C 2 48x20", "C 2 48x24", "C 2 48x32", "C 2 48x34", "C 2 48x36",
    "C 2 48x40", "C 2 52x26", "C 2 60x48", "C 2 68x48", "C 2 72x48",
    "C 3 60x48", "C 3 72x48",
    "C 4 60x48", "C 4 72x48", "C 4 80x40",
    "C 5 60x48", "C 5 72x48", "C 5 96x40", "C 5 96x48", "C 5 96x72",
]

DEFAULT_SETTINGS: Dict[str, str] = {
    "weekly_target_nk_sec": "26.0",
    "weekly_target_nk_tol": "1.0",
    "conveyor_lag_min": "3.5",
    "pail_liters": "17.0",
    "tong_kecil_pails": "8.0",
    "bak_cat_pails": "12.0",
    "shift1_hours": "08:00-16:00",
    "shift2_hours": "16:00-00:00",
    "active_kode_adonan": "",
    "sku_presets": json.dumps(OFFICIAL_SKU_PRESETS),
}


def get_db_path() -> Path:
    env_path = os.getenv("SQLITE_DB_PATH")
    return Path(env_path) if env_path else DEFAULT_DB_PATH


def _now_iso() -> str:
    return datetime.now(timezone.utc).isoformat()


def _connect() -> sqlite3.Connection:
    db_path = get_db_path()
    db_path.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(str(db_path), timeout=15)
    conn.row_factory = sqlite3.Row
    return conn


def init_db() -> None:
    """Initializes SQLite tables and seeds default settings if missing."""
    conn = _connect()
    try:
        cur = conn.cursor()
        cur.executescript(
            """
            CREATE TABLE IF NOT EXISTS settings (
                key TEXT PRIMARY KEY,
                value TEXT NOT NULL,
                updated_at TEXT NOT NULL
            );

            CREATE TABLE IF NOT EXISTS paint_batches (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                created_at TEXT NOT NULL,
                prod_date TEXT NOT NULL,
                week_code TEXT NOT NULL,
                shift TEXT NOT NULL,
                kode_adonan TEXT NOT NULL,
                drum_batch_no TEXT,
                drum_prod_date TEXT,
                paint_color TEXT,
                paint_batch_kg REAL,
                xylene_added_l REAL,
                xylene_type TEXT,
                xylene_serial TEXT,
                booth_temp_c REAL,
                target_nk_sec REAL,
                nk_raw_top REAL,
                nk_raw_mid REAL,
                nk_mix_top REAL,
                nk_mix_mid REAL,
                dipstick_sludge_ok INTEGER,
                rest_minutes REAL,
                filtered_100_150_mesh INTEGER,
                status TEXT,
                alerts_json TEXT,
                notes TEXT
            );

            CREATE TABLE IF NOT EXISTS paint_line_hourly (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                created_at TEXT NOT NULL,
                prod_date TEXT NOT NULL,
                week_code TEXT NOT NULL,
                shift TEXT NOT NULL,
                hour_slot TEXT NOT NULL,
                kode_adonan TEXT,
                is_transition INTEGER DEFAULT 0,
                pails_loaded_tong REAL,
                liters_loaded_tong REAL,
                booth_temp_c REAL,
                booth_rh_pct REAL,
                nk_tong_sec REAL,
                nk_bak_sec REAL,
                target_nk_sec REAL,
                xylene_topup_l REAL,
                xylene_type TEXT,
                pre_paint_pinpoints INTEGER,
                oven_ch4_temp_c REAL,
                curtain_status TEXT,
                startup_checklist_json TEXT,
                alerts_json TEXT,
                notes TEXT
            );

            CREATE TABLE IF NOT EXISTS qc_hourly (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                created_at TEXT NOT NULL,
                prod_date TEXT NOT NULL,
                week_code TEXT NOT NULL,
                shift TEXT NOT NULL,
                hour_slot TEXT NOT NULL,
                sku TEXT,
                kode_adonan TEXT,
                is_rework INTEGER DEFAULT 0,
                qty_a INTEGER DEFAULT 0,
                qty_b INTEGER DEFAULT 0,
                qty_c INTEGER DEFAULT 0,
                qty_d INTEGER DEFAULT 0,
                qty_e INTEGER DEFAULT 0,
                qty_pecah INTEGER DEFAULT 0,
                qty_total INTEGER DEFAULT 0,
                defect_c_json TEXT,
                pre_paint_pinpoint_check TEXT,
                problem_note TEXT,
                action_note TEXT,
                evaluation_note TEXT,
                alerts_json TEXT
            );

            CREATE TABLE IF NOT EXISTS process_control_logs (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                created_at TEXT NOT NULL,
                prod_date TEXT NOT NULL,
                week_code TEXT NOT NULL,
                shift TEXT NOT NULL,
                hour_slot TEXT NOT NULL,
                station TEXT NOT NULL,
                metrics_json TEXT,
                out_of_spec_json TEXT,
                issue_note TEXT,
                action_note TEXT
            );

            CREATE TABLE IF NOT EXISTS raw_telemetry (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                created_at TEXT NOT NULL,
                payload_json TEXT NOT NULL
            );

            CREATE TABLE IF NOT EXISTS solved_cases (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                created_at TEXT NOT NULL,
                prod_date TEXT NOT NULL,
                shift TEXT,
                symptom_category TEXT NOT NULL,
                sku TEXT,
                kode_adonan TEXT,
                root_cause TEXT NOT NULL,
                action_taken TEXT NOT NULL,
                result_evaluation TEXT,
                crater_before_pct REAL,
                crater_after_pct REAL
            );

            CREATE TABLE IF NOT EXISTS raw_material_coas (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                created_at TEXT NOT NULL,
                material_type TEXT NOT NULL,
                batch_no TEXT NOT NULL,
                supplier TEXT,
                product_name TEXT,
                prod_date TEXT,
                inspection_date TEXT,
                fc4_viscosity_sec REAL,
                solids_pct REAL,
                density_kg_l REAL,
                purity_pct REAL,
                moisture_pct REAL,
                qc_result TEXT,
                source TEXT DEFAULT 'manual',
                notes TEXT,
                UNIQUE(material_type, batch_no)
            );
            """
        )
        now = _now_iso()
        for key, value in DEFAULT_SETTINGS.items():
            cur.execute(
                "INSERT OR IGNORE INTO settings (key, value, updated_at) VALUES (?, ?, ?)",
                (key, value, now),
            )
        # Auto-migrate legacy 4-SKU placeholder list to the official 20-SKU list
        row = cur.execute("SELECT value FROM settings WHERE key = 'sku_presets'").fetchone()
        if row:
            try:
                existing_skus = json.loads(row["value"])
            except Exception:
                existing_skus = None
            if existing_skus == LEGACY_DEFAULT_SKUS:
                cur.execute(
                    "UPDATE settings SET value = ?, updated_at = ? WHERE key = 'sku_presets'",
                    (json.dumps(OFFICIAL_SKU_PRESETS), now),
                )
        # Pre-seed verified Fenzi AL-956 & Xylene CoAs from knowledge/fenzi_al956_tds_coa.md
        seed_coas = [
            ("PAINT", "264017", "Zhejiang Fenzi", "Fenzi Duralux AL-956", None, "2026-11-03", 175.0, 64.92, None, None, None, "PASS", "coa_verified", "Mid-spec viscosity (175s); verified from official CoA"),
            ("PAINT", "263824", "Zhejiang Fenzi", "Fenzi Duralux AL-956", None, "2026-11-03", 190.0, 64.37, None, None, None, "PASS", "coa_verified", "High-spec viscosity (190s); verified from official CoA"),
            ("PAINT", "263825", "Zhejiang Fenzi", "Fenzi Duralux AL-956", "2026-09", "2026-11-03", 195.0, 65.49, None, None, None, "PASS", "coa_verified", "Upper spec ceiling (195s); watch storage thickening & avoid over-dilution"),
            ("XYLENE", "B-G2801-4-1", "PT Mulya Adhi Paramita (ChemstationAsia)", "Xylene", "2026-01-06", "2026-01-12", None, None, 0.857, 97.42, 0.01, "PASS", "coa_verified", "Doc 019/COA/MAP/I/26 | IBP 136C, DP 139C, SG 0.857@28C, Color 5, No Free Acid"),
        ]
        for sc in seed_coas:
            cur.execute(
                """
                INSERT OR IGNORE INTO raw_material_coas (
                    created_at, material_type, batch_no, supplier, product_name,
                    prod_date, inspection_date, fc4_viscosity_sec, solids_pct,
                    density_kg_l, purity_pct, moisture_pct, qc_result, source, notes
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (now, *sc),
            )
        conn.commit()
    finally:
        conn.close()


def _parse_settings_rows(rows: List[sqlite3.Row]) -> Dict[str, Any]:
    raw = {r["key"]: r["value"] for r in rows}
    merged = {**DEFAULT_SETTINGS, **raw}
    sku_raw = merged.get("sku_presets", "[]")
    try:
        sku_list = json.loads(sku_raw) if isinstance(sku_raw, str) else sku_raw
        if not isinstance(sku_list, list):
            sku_list = []
    except json.JSONDecodeError:
        sku_list = [s.strip() for s in str(sku_raw).split(",") if s.strip()]

    return {
        "weekly_target_nk_sec": float(merged["weekly_target_nk_sec"]),
        "weekly_target_nk_tol": float(merged["weekly_target_nk_tol"]),
        "conveyor_lag_min": float(merged["conveyor_lag_min"]),
        "pail_liters": float(merged["pail_liters"]),
        "tong_kecil_pails": float(merged["tong_kecil_pails"]),
        "bak_cat_pails": float(merged["bak_cat_pails"]),
        "shift1_hours": merged["shift1_hours"],
        "shift2_hours": merged["shift2_hours"],
        "active_kode_adonan": merged["active_kode_adonan"],
        "sku_presets": sku_list,
    }


def get_settings() -> Dict[str, Any]:
    init_db()
    conn = _connect()
    try:
        rows = conn.execute("SELECT key, value FROM settings").fetchall()
        return _parse_settings_rows(rows)
    finally:
        conn.close()


def update_settings(patch: Dict[str, Any]) -> Dict[str, Any]:
    init_db()
    now = _now_iso()
    conn = _connect()
    try:
        for key, value in patch.items():
            if key not in DEFAULT_SETTINGS or value is None:
                continue
            serialized = json.dumps(value) if key == "sku_presets" else str(value)
            conn.execute(
                """
                INSERT INTO settings (key, value, updated_at) VALUES (?, ?, ?)
                ON CONFLICT(key) DO UPDATE SET value=excluded.value, updated_at=excluded.updated_at
                """,
                (key, serialized, now),
            )
        conn.commit()
        rows = conn.execute("SELECT key, value FROM settings").fetchall()
        return _parse_settings_rows(rows)
    finally:
        conn.close()


def _row_to_dict(row: sqlite3.Row, json_fields: List[str]) -> Dict[str, Any]:
    d = dict(row)
    for jf in json_fields:
        val = d.get(jf)
        new_key = jf[:-5] if jf.endswith("_json") else jf
        if isinstance(val, str) and val:
            try:
                parsed = json.loads(val)
            except json.JSONDecodeError:
                parsed = val
        else:
            parsed = [] if jf in ("alerts_json", "out_of_spec_json") else {}
        d.pop(jf, None)
        d[new_key] = parsed
    return d


def insert_paint_batch(data: Dict[str, Any]) -> Dict[str, Any]:
    init_db()
    conn = _connect()
    try:
        created_at = _now_iso()
        cur = conn.execute(
            """
            INSERT INTO paint_batches (
                created_at, prod_date, week_code, shift, kode_adonan,
                drum_batch_no, drum_prod_date, paint_color, paint_batch_kg,
                xylene_added_l, xylene_type, xylene_serial, booth_temp_c,
                target_nk_sec, nk_raw_top, nk_raw_mid, nk_mix_top, nk_mix_mid,
                dipstick_sludge_ok, rest_minutes, filtered_100_150_mesh,
                status, alerts_json, notes
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                created_at,
                data["prod_date"],
                data["week_code"],
                data["shift"],
                data["kode_adonan"],
                data.get("drum_batch_no"),
                data.get("drum_prod_date"),
                data.get("paint_color"),
                data.get("paint_batch_kg"),
                data.get("xylene_added_l"),
                data.get("xylene_type"),
                data.get("xylene_serial"),
                data.get("booth_temp_c"),
                data.get("target_nk_sec"),
                data.get("nk_raw_top"),
                data.get("nk_raw_mid"),
                data.get("nk_mix_top"),
                data.get("nk_mix_mid"),
                int(bool(data["dipstick_sludge_ok"])) if data.get("dipstick_sludge_ok") is not None else None,
                data.get("rest_minutes"),
                int(bool(data["filtered_100_150_mesh"])) if data.get("filtered_100_150_mesh") is not None else None,
                data.get("status", "OK"),
                json.dumps(data.get("alerts", []), ensure_ascii=False),
                data.get("notes"),
            ),
        )
        conn.commit()
        row = conn.execute("SELECT * FROM paint_batches WHERE id = ?", (cur.lastrowid,)).fetchone()
        return _row_to_dict(row, ["alerts_json"])
    finally:
        conn.close()


def list_paint_batches(
    prod_date: Optional[str] = None, shift: Optional[str] = None, limit: int = 100
) -> List[Dict[str, Any]]:
    init_db()
    clauses, params = [], []
    if prod_date:
        clauses.append("prod_date = ?")
        params.append(prod_date)
    if shift:
        clauses.append("shift = ?")
        params.append(shift)
    where = f"WHERE {' AND '.join(clauses)}" if clauses else ""
    params.append(limit)
    conn = _connect()
    try:
        rows = conn.execute(
            f"SELECT * FROM paint_batches {where} ORDER BY prod_date DESC, id DESC LIMIT ?", params
        ).fetchall()
        return [_row_to_dict(r, ["alerts_json"]) for r in rows]
    finally:
        conn.close()


def insert_line_check(data: Dict[str, Any]) -> Dict[str, Any]:
    init_db()
    conn = _connect()
    try:
        created_at = _now_iso()
        cur = conn.execute(
            """
            INSERT INTO paint_line_hourly (
                created_at, prod_date, week_code, shift, hour_slot, kode_adonan,
                is_transition, pails_loaded_tong, liters_loaded_tong, booth_temp_c,
                booth_rh_pct, nk_tong_sec, nk_bak_sec, target_nk_sec,
                xylene_topup_l, xylene_type, pre_paint_pinpoints, oven_ch4_temp_c,
                curtain_status, startup_checklist_json, alerts_json, notes
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                created_at,
                data["prod_date"],
                data["week_code"],
                data["shift"],
                data["hour_slot"],
                data.get("kode_adonan"),
                1 if data.get("is_transition") else 0,
                data.get("pails_loaded_tong"),
                data.get("liters_loaded_tong"),
                data.get("booth_temp_c"),
                data.get("booth_rh_pct"),
                data.get("nk_tong_sec"),
                data.get("nk_bak_sec"),
                data.get("target_nk_sec"),
                data.get("xylene_topup_l"),
                data.get("xylene_type"),
                data.get("pre_paint_pinpoints"),
                data.get("oven_ch4_temp_c"),
                data.get("curtain_status"),
                json.dumps(data.get("startup_checklist", {}), ensure_ascii=False),
                json.dumps(data.get("alerts", []), ensure_ascii=False),
                data.get("notes"),
            ),
        )
        conn.commit()
        row = conn.execute("SELECT * FROM paint_line_hourly WHERE id = ?", (cur.lastrowid,)).fetchone()
        return _row_to_dict(row, ["startup_checklist_json", "alerts_json"])
    finally:
        conn.close()


def list_line_checks(
    prod_date: Optional[str] = None, shift: Optional[str] = None, limit: int = 200
) -> List[Dict[str, Any]]:
    init_db()
    clauses, params = [], []
    if prod_date:
        clauses.append("prod_date = ?")
        params.append(prod_date)
    if shift:
        clauses.append("shift = ?")
        params.append(shift)
    where = f"WHERE {' AND '.join(clauses)}" if clauses else ""
    params.append(limit)
    conn = _connect()
    try:
        rows = conn.execute(
            f"SELECT * FROM paint_line_hourly {where} ORDER BY prod_date DESC, hour_slot ASC, id DESC LIMIT ?",
            params,
        ).fetchall()
        return [_row_to_dict(r, ["startup_checklist_json", "alerts_json"]) for r in rows]
    finally:
        conn.close()


def insert_qc_log(data: Dict[str, Any]) -> Dict[str, Any]:
    init_db()
    conn = _connect()
    try:
        created_at = _now_iso()
        cur = conn.execute(
            """
            INSERT INTO qc_hourly (
                created_at, prod_date, week_code, shift, hour_slot, sku,
                kode_adonan, is_rework, qty_a, qty_b, qty_c, qty_d, qty_e,
                qty_pecah, qty_total, defect_c_json, pre_paint_pinpoint_check,
                problem_note, action_note, evaluation_note, alerts_json
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                created_at,
                data["prod_date"],
                data["week_code"],
                data["shift"],
                data["hour_slot"],
                data.get("sku"),
                data.get("kode_adonan"),
                1 if data.get("is_rework") else 0,
                int(data.get("qty_a") or 0),
                int(data.get("qty_b") or 0),
                int(data.get("qty_c") or 0),
                int(data.get("qty_d") or 0),
                int(data.get("qty_e") or 0),
                int(data.get("qty_pecah") or 0),
                int(data.get("qty_total") or 0),
                json.dumps(data.get("defect_c_breakdown", {}), ensure_ascii=False),
                data.get("pre_paint_pinpoint_check"),
                data.get("problem_note"),
                data.get("action_note"),
                data.get("evaluation_note"),
                json.dumps(data.get("alerts", []), ensure_ascii=False),
            ),
        )
        conn.commit()
        row = conn.execute("SELECT * FROM qc_hourly WHERE id = ?", (cur.lastrowid,)).fetchone()
        return _row_to_dict(row, ["defect_c_json", "alerts_json"])
    finally:
        conn.close()


def list_qc_logs(
    prod_date: Optional[str] = None, shift: Optional[str] = None, limit: int = 300
) -> List[Dict[str, Any]]:
    init_db()
    clauses, params = [], []
    if prod_date:
        clauses.append("prod_date = ?")
        params.append(prod_date)
    if shift:
        clauses.append("shift = ?")
        params.append(shift)
    where = f"WHERE {' AND '.join(clauses)}" if clauses else ""
    params.append(limit)
    conn = _connect()
    try:
        rows = conn.execute(
            f"SELECT * FROM qc_hourly {where} ORDER BY prod_date DESC, hour_slot ASC, id DESC LIMIT ?",
            params,
        ).fetchall()
        return [_row_to_dict(r, ["defect_c_json", "alerts_json"]) for r in rows]
    finally:
        conn.close()


def insert_process_control(data: Dict[str, Any]) -> Dict[str, Any]:
    init_db()
    conn = _connect()
    try:
        created_at = _now_iso()
        cur = conn.execute(
            """
            INSERT INTO process_control_logs (
                created_at, prod_date, week_code, shift, hour_slot,
                station, metrics_json, out_of_spec_json, issue_note, action_note
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                created_at,
                data["prod_date"],
                data["week_code"],
                data["shift"],
                data["hour_slot"],
                data["station"],
                json.dumps(data.get("metrics", {}), ensure_ascii=False),
                json.dumps(data.get("out_of_spec", []), ensure_ascii=False),
                data.get("issue_note"),
                data.get("action_note"),
            ),
        )
        conn.commit()
        row = conn.execute("SELECT * FROM process_control_logs WHERE id = ?", (cur.lastrowid,)).fetchone()
        return _row_to_dict(row, ["metrics_json", "out_of_spec_json"])
    finally:
        conn.close()


def list_process_control(
    prod_date: Optional[str] = None,
    shift: Optional[str] = None,
    station: Optional[str] = None,
    limit: int = 200,
) -> List[Dict[str, Any]]:
    init_db()
    clauses, params = [], []
    if prod_date:
        clauses.append("prod_date = ?")
        params.append(prod_date)
    if shift:
        clauses.append("shift = ?")
        params.append(shift)
    if station:
        clauses.append("station = ?")
        params.append(station)
    where = f"WHERE {' AND '.join(clauses)}" if clauses else ""
    params.append(limit)
    conn = _connect()
    try:
        rows = conn.execute(
            f"SELECT * FROM process_control_logs {where} ORDER BY prod_date DESC, hour_slot ASC, id DESC LIMIT ?",
            params,
        ).fetchall()
        return [_row_to_dict(r, ["metrics_json", "out_of_spec_json"]) for r in rows]
    finally:
        conn.close()


def insert_raw_telemetry(record: Dict[str, Any]) -> None:
    init_db()
    conn = _connect()
    try:
        conn.execute(
            "INSERT INTO raw_telemetry (created_at, payload_json) VALUES (?, ?)",
            (_now_iso(), json.dumps(record, ensure_ascii=False)),
        )
        conn.commit()
    finally:
        conn.close()


def list_raw_telemetry(limit: int = 10) -> List[Dict[str, Any]]:
    init_db()
    conn = _connect()
    try:
        rows = conn.execute(
            "SELECT payload_json FROM raw_telemetry ORDER BY id DESC LIMIT ?", (limit,)
        ).fetchall()
        return [json.loads(r["payload_json"]) for r in reversed(rows)]
    finally:
        conn.close()


def insert_solved_case(data: Dict[str, Any]) -> Dict[str, Any]:
    init_db()
    conn = _connect()
    try:
        created_at = _now_iso()
        cur = conn.execute(
            """
            INSERT INTO solved_cases (
                created_at, prod_date, shift, symptom_category, sku,
                kode_adonan, root_cause, action_taken, result_evaluation,
                crater_before_pct, crater_after_pct
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                created_at,
                data["prod_date"],
                data.get("shift"),
                data["symptom_category"],
                data.get("sku"),
                data.get("kode_adonan"),
                data["root_cause"],
                data["action_taken"],
                data.get("result_evaluation"),
                data.get("crater_before_pct"),
                data.get("crater_after_pct"),
            ),
        )
        conn.commit()
        row = conn.execute("SELECT * FROM solved_cases WHERE id = ?", (cur.lastrowid,)).fetchone()
        return dict(row)
    finally:
        conn.close()


def list_solved_cases(symptom_category: Optional[str] = None, limit: int = 50) -> List[Dict[str, Any]]:
    init_db()
    clauses, params = [], []
    if symptom_category:
        clauses.append("LOWER(symptom_category) LIKE ?")
        params.append(f"%{symptom_category.strip().lower()}%")
    where = f"WHERE {' AND '.join(clauses)}" if clauses else ""
    params.append(limit)
    conn = _connect()
    try:
        rows = conn.execute(
            f"SELECT * FROM solved_cases {where} ORDER BY prod_date DESC, id DESC LIMIT ?",
            params,
        ).fetchall()
        return [dict(r) for r in rows]
    finally:
        conn.close()


def upsert_coa(data: Dict[str, Any]) -> Dict[str, Any]:
    init_db()
    conn = _connect()
    try:
        now = _now_iso()
        mat = (data.get("material_type") or "PAINT").strip().upper()
        batch_no = str(data["batch_no"]).strip()
        conn.execute(
            """
            INSERT INTO raw_material_coas (
                created_at, material_type, batch_no, supplier, product_name,
                prod_date, inspection_date, fc4_viscosity_sec, solids_pct,
                density_kg_l, purity_pct, moisture_pct, qc_result, source, notes
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            ON CONFLICT(material_type, batch_no) DO UPDATE SET
                supplier=excluded.supplier,
                product_name=excluded.product_name,
                prod_date=excluded.prod_date,
                inspection_date=excluded.inspection_date,
                fc4_viscosity_sec=excluded.fc4_viscosity_sec,
                solids_pct=excluded.solids_pct,
                density_kg_l=excluded.density_kg_l,
                purity_pct=excluded.purity_pct,
                moisture_pct=excluded.moisture_pct,
                qc_result=excluded.qc_result,
                source=excluded.source,
                notes=excluded.notes
            """,
            (
                now,
                mat,
                batch_no,
                data.get("supplier"),
                data.get("product_name"),
                data.get("prod_date"),
                data.get("inspection_date"),
                data.get("fc4_viscosity_sec"),
                data.get("solids_pct"),
                data.get("density_kg_l"),
                data.get("purity_pct"),
                data.get("moisture_pct"),
                data.get("qc_result"),
                data.get("source") or "manual",
                data.get("notes"),
            ),
        )
        conn.commit()
        row = conn.execute(
            "SELECT * FROM raw_material_coas WHERE material_type = ? AND batch_no = ?",
            (mat, batch_no),
        ).fetchone()
        return dict(row)
    finally:
        conn.close()


def list_coas(material_type: Optional[str] = None, limit: int = 100) -> List[Dict[str, Any]]:
    init_db()
    conn = _connect()
    try:
        if material_type:
            rows = conn.execute(
                "SELECT * FROM raw_material_coas WHERE material_type = ? ORDER BY id DESC LIMIT ?",
                (material_type.strip().upper(), limit),
            ).fetchall()
        else:
            rows = conn.execute(
                "SELECT * FROM raw_material_coas ORDER BY material_type ASC, id DESC LIMIT ?",
                (limit,),
            ).fetchall()
        return [dict(r) for r in rows]
    finally:
        conn.close()


def get_coa(material_type: str, batch_no: str) -> Optional[Dict[str, Any]]:
    init_db()
    conn = _connect()
    try:
        row = conn.execute(
            "SELECT * FROM raw_material_coas WHERE material_type = ? AND batch_no = ?",
            (material_type.strip().upper(), str(batch_no).strip()),
        ).fetchone()
        return dict(row) if row else None
    finally:
        conn.close()


def clear_all_data() -> None:
    """Clears all operational records while preserving settings."""
    init_db()
    conn = _connect()
    try:
        for table in [
            "paint_batches",
            "paint_line_hourly",
            "qc_hourly",
            "process_control_logs",
            "raw_telemetry",
            "solved_cases",
        ]:
            conn.execute(f"DELETE FROM {table}")
        conn.commit()
    finally:
        conn.close()
