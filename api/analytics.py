from collections import Counter, defaultdict
from datetime import date
from typing import Any, Dict, List, Optional, Tuple

from api.database import (
    get_settings,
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
    update_settings,
)


def iso_week_code(prod_date: str) -> str:
    """Converts YYYY-MM-DD into ISO week code like 2026-W52."""
    try:
        d = date.fromisoformat(prod_date)
        iso_year, iso_week, _ = d.isocalendar()
        return f"{iso_year}-W{iso_week:02d}"
    except Exception:
        return "UNKNOWN"


def _to_float(val: Any) -> Optional[float]:
    if val is None or val == "":
        return None
    try:
        return float(val)
    except (ValueError, TypeError):
        return None


def evaluate_batch_alerts(batch: Dict[str, Any]) -> List[str]:
    alerts: List[str] = []
    paint_kg = _to_float(batch.get("paint_batch_kg"))
    xylene_l = _to_float(batch.get("xylene_added_l"))
    booth_temp = _to_float(batch.get("booth_temp_c"))
    target_nk = _to_float(batch.get("target_nk_sec"))
    nk_top = _to_float(batch.get("nk_mix_top"))
    nk_mid = _to_float(batch.get("nk_mix_mid"))
    nk_vals = [v for v in (nk_top, nk_mid) if v is not None]
    avg_nk = sum(nk_vals) / len(nk_vals) if nk_vals else None
    x_type = (batch.get("xylene_type") or "").strip().upper()
    rest_min = _to_float(batch.get("rest_minutes"))

    if paint_kg is not None and xylene_l is not None:
        if 120 <= paint_kg <= 140 and xylene_l > 15.5:
            alerts.append(
                f"PERINGATAN OVER-DILUTION: Xylene {xylene_l:.1f} L untuk {paint_kg:.0f} kg terlalu banyak "
                "(batas SOP maks. 15.5 L; target 11–12.5 L @38–40°C atau 14–15 L @25–28°C)."
            )
        elif 75 <= paint_kg <= 85 and xylene_l > 9.5:
            alerts.append(
                f"PERINGATAN OVER-DILUTION: Xylene {xylene_l:.1f} L untuk top-up {paint_kg:.0f} kg terlalu banyak "
                "(batas SOP maks. 9.5 L; target 6.8–7.7 L @38–40°C)."
            )

    if booth_temp is not None and booth_temp > 38 and avg_nk is not None and avg_nk < 25:
        alerts.append(
            f"CAT TERLALU ENCER: Suhu booth {booth_temp:.1f}°C dengan NK {avg_nk:.2f} dtk (<25 dtk). "
            "Tambahkan cat murni AL-956 yang belum diencerkan."
        )

    if target_nk is not None and avg_nk is not None and abs(avg_nk - target_nk) > 1.0:
        drift = avg_nk - target_nk
        alerts.append(
            f"NK DI LUAR TARGET MINGGUAN: Rata-rata NK adonan {avg_nk:.2f} dtk (selisih {drift:+.2f} dtk "
            f"dari target {target_nk:.2f} dtk)."
        )

    if x_type == "L":
        alerts.append(
            "WASPADA XYLENE LAMA (L): Xylene bekas berisiko mengandung air/oli pemicu kawah (D/E). "
            "Pastikan sudah dicek atau gunakan Xylene Baru (B)."
        )

    if batch.get("dipstick_sludge_ok") is False:
        alerts.append("ENDAPAN DRUM: Dipstick menunjukkan masih ada sludge di dasar drum. Ulangi mixing 15–20 menit.")

    if rest_min is not None and rest_min < 15:
        alerts.append(
            f"WAKTU ISTIRAHAT KURANG: Baru {rest_min:.0f} menit (SOP de-aeration min. 15 menit agar gelembung hilang)."
        )

    if batch.get("filtered_100_150_mesh") is False:
        alerts.append("BELUM DISARING: Wajib saring melalui nylon bag 100–150 mesh sebelum masuk Tong Kecil.")

    return alerts


def evaluate_line_alerts(line_check: Dict[str, Any], settings: Dict[str, Any]) -> List[str]:
    alerts: List[str] = []
    nk_bak = _to_float(line_check.get("nk_bak_sec"))
    target_nk = _to_float(line_check.get("target_nk_sec")) or _to_float(settings.get("weekly_target_nk_sec"))
    tol = _to_float(settings.get("weekly_target_nk_tol")) or 1.0
    booth_temp = _to_float(line_check.get("booth_temp_c"))
    booth_rh = _to_float(line_check.get("booth_rh_pct"))
    pinpoints = line_check.get("pre_paint_pinpoints")
    oven_ch4 = _to_float(line_check.get("oven_ch4_temp_c"))
    curtain = (line_check.get("curtain_status") or "").strip().upper()
    x_topup = _to_float(line_check.get("xylene_topup_l")) or 0.0
    x_type = (line_check.get("xylene_type") or "").strip().upper()
    pails_loaded = _to_float(line_check.get("pails_loaded_tong"))

    if nk_bak is not None and target_nk is not None and abs(nk_bak - target_nk) > tol:
        drift = nk_bak - target_nk
        alerts.append(
            f"NK BAK MELENCENG: {nk_bak:.2f} dtk ({drift:+.2f} dtk dari target mingguan {target_nk:.2f} ±{tol:.1f} dtk)."
        )

    if booth_temp is not None:
        if booth_temp > 38 and nk_bak is not None and nk_bak < 25:
            alerts.append(
                f"CAT OVER-DILUTED (SUHU TINGGI): Suhu booth {booth_temp:.1f}°C & NK Bak {nk_bak:.2f} dtk (<25 dtk)."
            )
        elif booth_temp < 25 or booth_temp > 28:
            alerts.append(
                f"SUHU RUANG CAT DI LUAR TARGET: {booth_temp:.1f}°C (target Form Process Control: 25–28°C)."
            )

    if booth_rh is not None and (booth_rh < 40 or booth_rh > 50):
        alerts.append(
            f"RH RUANG CAT DI LUAR TARGET: {booth_rh:.1f}% (target: 40–50%). RH >50% meningkatkan risiko kawah/embun."
        )

    if pinpoints is not None and pinpoints > 0:
        alerts.append(
            f"ALERT UPSTREAM (PINPOINT PRE-PAINT): {pinpoints} titik terdeteksi sebelum Pisau Cat. "
            "JANGAN ubah racikan cat — cek Washer (TDS/pH/Air Knife) & Sputtering."
        )

    if oven_ch4 is not None and oven_ch4 > 70:
        alerts.append(
            f"OVEN CH.4 PANAS: {oven_ch4:.1f}°C melebihi batas SOP 70°C (risiko panas masuk ke booth cat / solvent-pop)."
        )

    if curtain == "NG":
        alerts.append("TIRAI / BUSA NG: Cek busa di Bak Cat, filter, pompa sirkulasi, dan istirahatkan cat.")

    if x_type == "L" and x_topup > 0:
        alerts.append(
            f"WASPADA TOP-UP XYLENE LAMA (L): {x_topup:.1f} L ditambahkan. Risiko kontaminasi air/oli pemicu kawah."
        )

    if line_check.get("is_transition") and pails_loaded is not None and pails_loaded > 0:
        pail_l = float(settings.get("pail_liters", 17.0))
        tong_l = float(settings.get("tong_kecil_pails", 8.0)) * pail_l
        bak_l = float(settings.get("bak_cat_pails", 12.0)) * pail_l
        total_sys_l = max(tong_l + bak_l, 1.0)
        added_l = pails_loaded * pail_l
        est_share = min(100.0, (added_l / total_sys_l) * 100.0)
        alerts.append(
            f"INFO TRANSISI ADONAN (A→B): Masuk {pails_loaded:.1f} pail ({added_l:.0f} L). "
            f"Estimasi porsi adonan baru di sistem sirkulasi (Tong {tong_l:.0f} L + Bak {bak_l:.0f} L) ≈ {est_share:.0f}%."
        )

    return alerts


def evaluate_qc_alerts(qc_log: Dict[str, Any]) -> List[str]:
    alerts: List[str] = []
    qty_a = int(qc_log.get("qty_a") or 0)
    qty_b = int(qc_log.get("qty_b") or 0)
    qty_c = int(qc_log.get("qty_c") or 0)
    qty_d = int(qc_log.get("qty_d") or 0)
    qty_e = int(qc_log.get("qty_e") or 0)
    qty_pecah = int(qc_log.get("qty_pecah") or 0)
    qty_total = qty_a + qty_b + qty_c + qty_d + qty_e + qty_pecah
    crater_total = qty_d + qty_e
    breakdown = qc_log.get("defect_c_breakdown") or {}

    if crater_total > 10:
        alerts.append(
            f"ESKALASI KAWAH WAJIB: D+E = {crater_total} pcs (D={qty_d}, E={qty_e}) > 10 pcs/jam! "
            "Segera beri tahu Operator Cat, cek Pinpoint Pre-Paint, NK-2 Bak Cat, dan jenis Xylene (B/L)."
        )

    if qty_a == 0 and qty_total > 0 and not qc_log.get("is_rework"):
        alerts.append(
            "GRADE A = 0 PCS: Tidak ada produk sempurna pada catatan jam ini. "
            "Wajib isi Permasalahan, Cek Pinpoint, dan Tindakan."
        )

    if qty_c > 0 and isinstance(breakdown, dict):
        b_sum = sum(int(v or 0) for v in breakdown.values())
        if b_sum > 0 and b_sum != qty_c:
            alerts.append(
                f"SELISIH BREAKDOWN C: Qty C = {qty_c}, tetapi jumlah rincian defect C = {b_sum}. Mohon periksa."
            )

    return alerts


# (field_key, label, min_val, max_val, unit)
PROCESS_SPEC_RULES: Dict[str, List[Tuple[str, str, Optional[float], Optional[float], str]]] = {
    "WASHING": [
        ("suhu_air_citrun", "Suhu Air Citrun", 75.0, 90.0, "°C"),
        ("tds_air_demin", "TDS Air Demin", None, 100.0, "ppm"),
        ("ph_air_demin", "pH Air Demin", 6.0, 8.0, ""),
        ("ph_air_sabun", "pH Air Sabun", 7.0, 9.0, ""),
        ("tds_air_sabun", "TDS Air Sabun", 150.0, 300.0, "ppm"),
        ("suhu_heater_washing", "Suhu Heater Oven Washing", 100.0, 350.0, "°C"),
    ],
    "CHAMBER": [
        ("tekanan_ch1", "Tekanan Chamber 1", -1.0, 0.0, "bar"),
        ("tekanan_ch2", "Tekanan Chamber 2", -2.0, -1.0, "bar"),
        ("tekanan_ch3", "Tekanan Chamber 3", -3.0, -2.0, "bar"),
        ("tekanan_ch4", "Tekanan Chamber 4", -3.2, -2.8, "bar"),
        ("tekanan_ch5", "Tekanan Chamber 5", -3.0, -2.0, "bar"),
        ("tekanan_ch6", "Tekanan Chamber 6", -2.0, -1.0, "bar"),
        ("tekanan_ch7", "Tekanan Chamber 7", -1.0, 0.0, "bar"),
        ("cycle_time_sec", "Cycle Time Conveyor", 53.0, 63.0, "dtk"),
        ("ampere_t1", "Ampere Target 1", 20.0, 25.0, "A"),
        ("volt_t1", "Voltase Target 1", None, 350.0, "V"),
        ("ampere_t2", "Ampere Target 2", 20.0, 25.0, "A"),
        ("volt_t2", "Voltase Target 2", None, 350.0, "V"),
        ("ampere_t3", "Ampere Target 3", 20.0, 25.0, "A"),
        ("volt_t3", "Voltase Target 3", None, 350.0, "V"),
        ("ampere_t4", "Ampere Target 4", 20.0, 25.0, "A"),
        ("volt_t4", "Voltase Target 4", None, 350.0, "V"),
        ("ampere_t5", "Ampere Target 5", 20.0, 25.0, "A"),
        ("volt_t5", "Voltase Target 5", None, 350.0, "V"),
        ("ampere_t6", "Ampere Target 6", 20.0, 25.0, "A"),
        ("volt_t6", "Voltase Target 6", None, 350.0, "V"),
    ],
    "CAT": [
        ("suhu_ruang_cat", "Suhu Ruang Produksi Cat", 25.0, 28.0, "°C"),
        ("rh_ruang_cat", "RH Ruang Produksi Cat", 40.0, 50.0, "%"),
    ],
    "OVEN": [
        ("oven_g1_2", "Suhu Oven Group 1&2", 210.0, 220.0, "°C"),
        ("oven_g3_4", "Suhu Oven Group 3&4", 225.0, 230.0, "°C"),
        ("oven_g5_6", "Suhu Oven Group 5&6", 230.0, 235.0, "°C"),
        ("oven_g7_8", "Suhu Oven Group 7&8", 230.0, 235.0, "°C"),
        ("oven_g9_10", "Suhu Oven Group 9&10", 220.0, 225.0, "°C"),
    ],
}


def evaluate_process_control(station: str, metrics: Dict[str, Any]) -> List[str]:
    flags: List[str] = []
    st = station.strip().upper()
    rules = PROCESS_SPEC_RULES.get(st, [])

    for key, label, lo, hi, unit in rules:
        val = _to_float(metrics.get(key))
        if val is None:
            continue
        if st == "WASHING" and key == "tds_air_demin":
            if val >= 100.0:
                flags.append(f"{label} di luar target: {val:.1f} {unit} (harus < 100 {unit})")
            continue
        if lo is not None and val < lo:
            rng = f"{lo:g}–{hi:g} {unit}".strip() if hi is not None else f"≥ {lo:g} {unit}".strip()
            flags.append(f"{label} terlalu rendah: {val:g} {unit} (target: {rng})")
        elif hi is not None and val > hi:
            rng = f"{lo:g}–{hi:g} {unit}".strip() if lo is not None else f"≤ {hi:g} {unit}".strip()
            flags.append(f"{label} terlalu tinggi: {val:g} {unit} (target: {rng})")

    for k, v in metrics.items():
        if isinstance(v, str) and v.strip().upper() in ("NG", "KOTOR", "TERSUMBAT", "KURANG", "ROBEK", "TIDAK"):
            flags.append(f"{k.replace('_', ' ').title()}: status '{v}' (perlu tindakan koreksi)")

    return flags


def get_shift_summary(prod_date: Optional[str] = None, shift: Optional[str] = None) -> Dict[str, Any]:
    settings = get_settings()
    batches = list_paint_batches(prod_date=prod_date, shift=shift, limit=200)
    line_checks = list_line_checks(prod_date=prod_date, shift=shift, limit=200)
    qc_logs = list_qc_logs(prod_date=prod_date, shift=shift, limit=500)
    pc_logs = list_process_control(prod_date=prod_date, shift=shift, limit=300)

    fp = {"a": 0, "b": 0, "c": 0, "d": 0, "e": 0, "pecah": 0, "total": 0}
    rw = {"a": 0, "b": 0, "c": 0, "d": 0, "e": 0, "pecah": 0, "total": 0}
    defect_c_counter: Counter = Counter()
    sku_crater_counter: Counter = Counter()

    for q in qc_logs:
        target = rw if q.get("is_rework") else fp
        target["a"] += int(q.get("qty_a") or 0)
        target["b"] += int(q.get("qty_b") or 0)
        target["c"] += int(q.get("qty_c") or 0)
        target["d"] += int(q.get("qty_d") or 0)
        target["e"] += int(q.get("qty_e") or 0)
        target["pecah"] += int(q.get("qty_pecah") or 0)
        target["total"] += int(q.get("qty_total") or 0)

        if not q.get("is_rework"):
            bd = q.get("defect_c") or {}
            if isinstance(bd, dict):
                for dk, dv in bd.items():
                    if int(dv or 0) > 0:
                        defect_c_counter[dk] += int(dv or 0)
            craters = int(q.get("qty_d") or 0) + int(q.get("qty_e") or 0)
            if craters > 0 and q.get("sku"):
                sku_crater_counter[q["sku"]] += craters

    fp_total = fp["total"]
    grade_a_pct = round((fp["a"] / fp_total) * 100, 1) if fp_total else 0.0
    good_ab_pct = round(((fp["a"] + fp["b"]) / fp_total) * 100, 1) if fp_total else 0.0
    crater_de_pct = round(((fp["d"] + fp["e"]) / fp_total) * 100, 1) if fp_total else 0.0

    nk_vals = [float(x["nk_bak_sec"]) for x in line_checks if x.get("nk_bak_sec") is not None]
    temp_vals = [float(x["booth_temp_c"]) for x in line_checks if x.get("booth_temp_c") is not None]
    rh_vals = [float(x["booth_rh_pct"]) for x in line_checks if x.get("booth_rh_pct") is not None]

    hours_set = set()
    line_by_hour: Dict[str, List[Dict[str, Any]]] = defaultdict(list)
    qc_by_hour: Dict[str, List[Dict[str, Any]]] = defaultdict(list)
    pc_by_hour: Dict[str, List[Dict[str, Any]]] = defaultdict(list)
    batch_by_code: Dict[str, Dict[str, Any]] = {b["kode_adonan"]: b for b in batches if b.get("kode_adonan")}

    for lc in line_checks:
        h = lc.get("hour_slot") or "Lainnya"
        hours_set.add(h)
        line_by_hour[h].append(lc)
    for q in qc_logs:
        h = q.get("hour_slot") or "Lainnya"
        hours_set.add(h)
        qc_by_hour[h].append(q)
    for p in pc_logs:
        h = p.get("hour_slot") or "Lainnya"
        hours_set.add(h)
        pc_by_hour[h].append(p)

    timeline = []
    for h in sorted(hours_set):
        lcs = line_by_hour.get(h, [])
        qcs = qc_by_hour.get(h, [])
        pcs = pc_by_hour.get(h, [])
        latest_lc = lcs[0] if lcs else None

        qa = sum(int(q.get("qty_a") or 0) for q in qcs if not q.get("is_rework"))
        qb = sum(int(q.get("qty_b") or 0) for q in qcs if not q.get("is_rework"))
        qc_cnt = sum(int(q.get("qty_c") or 0) for q in qcs if not q.get("is_rework"))
        qd = sum(int(q.get("qty_d") or 0) for q in qcs if not q.get("is_rework"))
        qe = sum(int(q.get("qty_e") or 0) for q in qcs if not q.get("is_rework"))
        qtot = sum(int(q.get("qty_total") or 0) for q in qcs if not q.get("is_rework"))

        kode_adonan = (
            (latest_lc.get("kode_adonan") if latest_lc else None)
            or next((q.get("kode_adonan") for q in qcs if q.get("kode_adonan")), None)
            or ""
        )
        batch_info = batch_by_code.get(kode_adonan)
        hour_alerts: List[str] = []
        for x in lcs:
            hour_alerts.extend(x.get("alerts") or [])
        for x in qcs:
            hour_alerts.extend(x.get("alerts") or [])
        for x in pcs:
            for flag in x.get("out_of_spec") or []:
                hour_alerts.append(f"[{x['station']}] {flag}")

        timeline.append(
            {
                "hour_slot": h,
                "kode_adonan": kode_adonan,
                "is_transition": bool(latest_lc and latest_lc.get("is_transition")),
                "nk_bak_sec": latest_lc.get("nk_bak_sec") if latest_lc else None,
                "booth_temp_c": latest_lc.get("booth_temp_c") if latest_lc else None,
                "booth_rh_pct": latest_lc.get("booth_rh_pct") if latest_lc else None,
                "pre_paint_pinpoints": latest_lc.get("pre_paint_pinpoints") if latest_lc else None,
                "oven_ch4_temp_c": latest_lc.get("oven_ch4_temp_c") if latest_lc else None,
                "xylene_batch_l": batch_info.get("xylene_added_l") if batch_info else None,
                "qc_a": qa,
                "qc_b": qb,
                "qc_c": qc_cnt,
                "qc_d": qd,
                "qc_e": qe,
                "qc_total": qtot,
                "alert_count": len(hour_alerts),
                "alerts": hour_alerts,
            }
        )

    suggestions: List[Dict[str, str]] = []
    batch_alerts = [a for b in batches for a in (b.get("alerts") or [])]
    pc_flags = [f"[{p['station']}] {fl}" for p in pc_logs for fl in (p.get("out_of_spec") or [])]

    if fp["d"] + fp["e"] > 10:
        top_sku = sku_crater_counter.most_common(1)[0] if sku_crater_counter else None
        sku_note = f" (paling tinggi di SKU {top_sku[0]}: {top_sku[1]} pcs)" if top_sku else ""
        suggestions.append(
            {
                "severity": "critical",
                "title": f"Lonjakan Kawah (D+E = {fp['d'] + fp['e']} pcs / {crater_de_pct}%)",
                "detail": (
                    f"Terjadi kawah signifikan{sku_note}. Lakukan urutan cek: "
                    "(1) Pinpoint Pre-Paint sebelum Pisau Cat, (2) NK-2 di Bak Cat vs target mingguan, "
                    "(3) Dosis & jenis Xylene (B vs L), (4) RH ruang cat & Oven Ch.4."
                ),
            }
        )

    over_diluted = [b for b in batches if any("OVER-DILUTION" in a for a in (b.get("alerts") or []))]
    if over_diluted:
        b = over_diluted[0]
        suggestions.append(
            {
                "severity": "critical",
                "title": f"Adonan {b['kode_adonan']} Over-Diluted ({b.get('xylene_added_l')} L / {b.get('paint_batch_kg')} kg)",
                "detail": (
                    "Dosis Xylene melewati batas SOP-PRD-AL956-002 (maks. 15.5 L untuk 130 kg atau 9.5 L untuk 80 kg). "
                    "Ini penyebab paling umum kawah dan Grade A = 0."
                ),
            }
        )

    if any(x.get("pre_paint_pinpoints") and x["pre_paint_pinpoints"] > 0 for x in line_checks):
        suggestions.append(
            {
                "severity": "critical",
                "title": "Terdeteksi Pinpoint Pre-Paint (Masalah Upstream)",
                "detail": (
                    "Cacat muncul sebelum Pisau Cat — JANGAN ubah racikan cat. Periksa TDS/pH Air Demin di Station Washing, "
                    "air knife pengering, dan kebersihan roller/ruang output chamber."
                ),
            }
        )

    if pc_flags:
        suggestions.append(
            {
                "severity": "warning",
                "title": f"{len(pc_flags)} Parameter Form Process Control Di Luar Target",
                "detail": "Temuan utama: " + " | ".join(pc_flags[:3]) + (" ..." if len(pc_flags) > 3 else ""),
            }
        )

    reused_x = [b for b in batches if (b.get("xylene_type") or "").upper() == "L"]
    if reused_x:
        suggestions.append(
            {
                "severity": "warning",
                "title": "Penggunaan Xylene Lama (L) Terdeteksi",
                "detail": (
                    "Xylene lama dapat membawa kelembapan/oli. Uji coba satu batch penuh dengan Xylene Baru (B) "
                    "untuk membandingkan penurunan kawah."
                ),
            }
        )

    if not suggestions:
        if fp_total == 0 and not batches and not line_checks:
            suggestions.append(
                {
                    "severity": "ok",
                    "title": "Belum Ada Data Shift Ini",
                    "detail": "Mulai input di tab Adonan, Line Cat, QC, atau klik 'Muat Data Contoh' di tab Analisis untuk melihat dashboard lengkap.",
                }
            )
        else:
            suggestions.append(
                {
                    "severity": "ok",
                    "title": "Proses Berjalan Stabil",
                    "detail": f"Grade A: {grade_a_pct}%, Good (A+B): {good_ab_pct}%, Kawah (D+E): {crater_de_pct}%. Pertahankan kontrol NK-2 per jam.",
                }
            )

    return {
        "prod_date": prod_date,
        "shift": shift,
        "conveyor_lag_min": settings["conveyor_lag_min"],
        "pail_liters": settings["pail_liters"],
        "tong_kecil_pails": settings["tong_kecil_pails"],
        "bak_cat_pails": settings["bak_cat_pails"],
        "target_nk_sec": settings["weekly_target_nk_sec"],
        "kpis": {
            "first_pass": fp,
            "rework": rw,
            "grade_a_pct": grade_a_pct,
            "good_ab_pct": good_ab_pct,
            "crater_de_pct": crater_de_pct,
            "avg_nk_bak": round(sum(nk_vals) / len(nk_vals), 2) if nk_vals else None,
            "min_nk_bak": round(min(nk_vals), 2) if nk_vals else None,
            "max_nk_bak": round(max(nk_vals), 2) if nk_vals else None,
            "avg_booth_temp": round(sum(temp_vals) / len(temp_vals), 1) if temp_vals else None,
            "avg_booth_rh": round(sum(rh_vals) / len(rh_vals), 1) if rh_vals else None,
            "batches_count": len(batches),
            "batch_alert_count": len(batch_alerts),
            "process_oos_count": len(pc_flags),
        },
        "top_defects_c": [{"defect": k, "qty": v} for k, v in defect_c_counter.most_common(5)],
        "top_crater_skus": [{"sku": k, "qty": v} for k, v in sku_crater_counter.most_common(5)],
        "process_oos": pc_flags[:10],
        "suggestions": suggestions,
        "timeline": timeline,
    }


def get_weekly_trial_scorecard() -> Dict[str, Any]:
    batches = list_paint_batches(limit=1000)
    line_checks = list_line_checks(limit=1000)
    qc_logs = list_qc_logs(limit=2000)

    weeks: Dict[str, Dict[str, Any]] = defaultdict(
        lambda: {
            "targets": [],
            "nk_bak": [],
            "booth_temp": [],
            "booth_rh": [],
            "xylene_per_130": [],
            "fp_a": 0,
            "fp_b": 0,
            "fp_d": 0,
            "fp_e": 0,
            "fp_total": 0,
            "drum_batches": set(),
        }
    )

    for b in batches:
        w = b.get("week_code") or iso_week_code(b["prod_date"])
        if b.get("target_nk_sec") is not None:
            weeks[w]["targets"].append(float(b["target_nk_sec"]))
        if b.get("drum_batch_no"):
            weeks[w]["drum_batches"].add(str(b["drum_batch_no"]))
        pkg = _to_float(b.get("paint_batch_kg"))
        xl = _to_float(b.get("xylene_added_l"))
        if pkg and xl and pkg > 0:
            weeks[w]["xylene_per_130"].append((xl / pkg) * 130.0)

    for lc in line_checks:
        w = lc.get("week_code") or iso_week_code(lc["prod_date"])
        if lc.get("target_nk_sec") is not None:
            weeks[w]["targets"].append(float(lc["target_nk_sec"]))
        if lc.get("nk_bak_sec") is not None:
            weeks[w]["nk_bak"].append(float(lc["nk_bak_sec"]))
        if lc.get("booth_temp_c") is not None:
            weeks[w]["booth_temp"].append(float(lc["booth_temp_c"]))
        if lc.get("booth_rh_pct") is not None:
            weeks[w]["booth_rh"].append(float(lc["booth_rh_pct"]))

    for q in qc_logs:
        if q.get("is_rework"):
            continue
        w = q.get("week_code") or iso_week_code(q["prod_date"])
        weeks[w]["fp_a"] += int(q.get("qty_a") or 0)
        weeks[w]["fp_b"] += int(q.get("qty_b") or 0)
        weeks[w]["fp_d"] += int(q.get("qty_d") or 0)
        weeks[w]["fp_e"] += int(q.get("qty_e") or 0)
        weeks[w]["fp_total"] += int(q.get("qty_total") or 0)

    rows = []
    for w in sorted(weeks.keys(), reverse=True):
        d = weeks[w]
        tot = d["fp_total"]
        a_pct = round((d["fp_a"] / tot) * 100, 1) if tot else 0.0
        good_pct = round(((d["fp_a"] + d["fp_b"]) / tot) * 100, 1) if tot else 0.0
        crater_pct = round(((d["fp_d"] + d["fp_e"]) / tot) * 100, 1) if tot else 0.0
        target_nk = round(sum(d["targets"]) / len(d["targets"]), 1) if d["targets"] else None
        avg_nk = round(sum(d["nk_bak"]) / len(d["nk_bak"]), 2) if d["nk_bak"] else None
        avg_temp = round(sum(d["booth_temp"]) / len(d["booth_temp"]), 1) if d["booth_temp"] else None
        avg_rh = round(sum(d["booth_rh"]) / len(d["booth_rh"]), 1) if d["booth_rh"] else None
        avg_xyl = round(sum(d["xylene_per_130"]) / len(d["xylene_per_130"]), 1) if d["xylene_per_130"] else None

        if tot == 0:
            verdict = "Belum ada QC"
        elif crater_pct <= 5 and a_pct >= 60:
            verdict = "Sangat Baik"
        elif crater_pct <= 15:
            verdict = "Cukup / Lanjutkan"
        else:
            verdict = "Perlu Koreksi"

        rows.append(
            {
                "week_code": w,
                "target_nk_sec": target_nk,
                "avg_nk_bak": avg_nk,
                "avg_booth_temp": avg_temp,
                "avg_booth_rh": avg_rh,
                "avg_xylene_per_130kg": avg_xyl,
                "drum_batches": sorted(d["drum_batches"]),
                "first_pass_total": tot,
                "grade_a_pct": a_pct,
                "good_ab_pct": good_pct,
                "crater_de_pct": crater_pct,
                "verdict": verdict,
            }
        )

    valid_rows = [r for r in rows if r["first_pass_total"] > 0]
    if valid_rows:
        best = max(valid_rows, key=lambda r: (r["grade_a_pct"], -r["crater_de_pct"]))
        recommendation = (
            f"Minggu terbaik sementara: {best['week_code']} (Target NK {best['target_nk_sec'] or '-'} dtk, "
            f"aktual {best['avg_nk_bak'] or '-'} dtk, Xylene ≈ {best['avg_xylene_per_130kg'] or '-'} L/130kg) "
            f"dengan Grade A {best['grade_a_pct']}% dan Kawah {best['crater_de_pct']}%. "
            "Pertahankan atau uji ±0.5 dtk di sekitar angka ini."
        )
    else:
        recommendation = (
            "Belum cukup data QC mingguan. Gunakan target awal sesuai SOP-PRD-AL956-002: "
            "25–27 dtk (suhu booth 38–40°C) atau 28–32 dtk (suhu booth 25–28°C)."
        )

    return {"weeks": rows, "recommendation": recommendation}


def _thickness_prefix(sku: Optional[str]) -> str:
    if not sku:
        return "Lainnya"
    parts = sku.strip().split()
    if len(parts) >= 2 and parts[0].upper() == "C":
        return f"C {parts[1]}"
    return parts[0]


def get_pattern_analysis() -> Dict[str, Any]:
    """Scans historical records to surface real statistical defect/process patterns."""
    batches = list_paint_batches(limit=1000)
    line_checks = list_line_checks(limit=1000)
    qc_logs = list_qc_logs(limit=2000)
    pc_logs = list_process_control(limit=1000)

    batch_by_code = {b["kode_adonan"]: b for b in batches if b.get("kode_adonan")}
    line_by_slot: Dict[Tuple[str, str, str], Dict[str, Any]] = {}
    for lc in line_checks:
        key = (lc["prod_date"], lc["shift"], lc["hour_slot"])
        line_by_slot.setdefault(key, lc)

    def _new_bucket():
        return {"a": 0, "b": 0, "c": 0, "d": 0, "e": 0, "total": 0}

    def _add(bucket, q):
        bucket["a"] += int(q.get("qty_a") or 0)
        bucket["b"] += int(q.get("qty_b") or 0)
        bucket["c"] += int(q.get("qty_c") or 0)
        bucket["d"] += int(q.get("qty_d") or 0)
        bucket["e"] += int(q.get("qty_e") or 0)
        bucket["total"] += int(q.get("qty_total") or 0)

    def _crater_pct(b):
        return round(((b["d"] + b["e"]) / b["total"]) * 100, 1) if b["total"] else None

    def _grade_a_pct(b):
        return round((b["a"] / b["total"]) * 100, 1) if b["total"] else None

    dil_over, dil_ok = _new_bucket(), _new_bucket()
    rh_high, rh_ok = _new_bucket(), _new_bucket()
    xyl_l, xyl_b = _new_bucket(), _new_bucket()
    nk_bands = {
        "<25 dtk": _new_bucket(),
        "25–27 dtk": _new_bucket(),
        "27–30 dtk": _new_bucket(),
        ">30 dtk": _new_bucket(),
    }
    thickness_map: Dict[str, Dict[str, Any]] = defaultdict(_new_bucket)

    fp_qcs = [q for q in qc_logs if not q.get("is_rework") and (q.get("qty_total") or 0) > 0]
    for q in fp_qcs:
        _add(thickness_map[_thickness_prefix(q.get("sku"))], q)
        slot_key = (q["prod_date"], q["shift"], q["hour_slot"])
        lc = line_by_slot.get(slot_key)
        kode = (q.get("kode_adonan") or (lc.get("kode_adonan") if lc else "") or "").replace("A→B", "A").strip()
        batch = batch_by_code.get(q.get("kode_adonan") or "") or batch_by_code.get(kode)

        if batch:
            pkg = _to_float(batch.get("paint_batch_kg"))
            xl = _to_float(batch.get("xylene_added_l"))
            if pkg and xl and pkg > 0:
                norm_130 = (xl / pkg) * 130.0
                _add(dil_over if norm_130 > 15.5 else dil_ok, q)
            xt = (batch.get("xylene_type") or "").strip().upper()
            if xt == "L":
                _add(xyl_l, q)
            elif xt == "B":
                _add(xyl_b, q)

        if lc:
            rh = _to_float(lc.get("booth_rh_pct"))
            if rh is not None:
                _add(rh_high if rh > 50 else rh_ok, q)
            nk = _to_float(lc.get("nk_bak_sec"))
            if nk is not None:
                if nk < 25:
                    _add(nk_bands["<25 dtk"], q)
                elif nk < 27:
                    _add(nk_bands["25–27 dtk"], q)
                elif nk <= 30:
                    _add(nk_bands["27–30 dtk"], q)
                else:
                    _add(nk_bands[">30 dtk"], q)

    patterns: List[Dict[str, str]] = []

    if dil_over["total"] > 0:
        cp_over = _crater_pct(dil_over)
        cp_ok = _crater_pct(dil_ok)
        impact = (
            f"Over-diluted: {cp_over}% kawah ({dil_over['total']} pcs)"
            + (f" vs Sesuai SOP: {cp_ok}% ({dil_ok['total']} pcs)" if dil_ok["total"] > 0 else "")
        )
        patterns.append(
            {
                "factor": "Dosis Xylene (Over-Dilution)",
                "severity": "critical" if (cp_over or 0) > 15 else "warning",
                "finding": (
                    "Batch dengan Xylene >15.5 L per 130 kg memiliki tingkat kawah (D+E) jauh lebih tinggi. "
                    "Ini pola kuat Solvent-Pop akibat pelarut berlebih."
                ),
                "impact": impact,
            }
        )

    if rh_high["total"] > 0:
        cp_rh = _crater_pct(rh_high)
        cp_rh_ok = _crater_pct(rh_ok)
        impact = (
            f"RH >50%: {cp_rh}% kawah ({rh_high['total']} pcs)"
            + (f" vs RH ≤50%: {cp_rh_ok}% ({rh_ok['total']} pcs)" if rh_ok["total"] > 0 else "")
        )
        patterns.append(
            {
                "factor": "Kelembapan Ruang Cat (RH)",
                "severity": "warning" if (cp_rh or 0) > 10 else "ok",
                "finding": (
                    "Jam produksi dengan RH >50% berkorelasi dengan kawah / embun mikro pada cat tunggal AL-956."
                ),
                "impact": impact,
            }
        )

    if xyl_l["total"] > 0:
        patterns.append(
            {
                "factor": "Jenis Xylene (Lama vs Baru)",
                "severity": "warning",
                "finding": (
                    "Xylene Lama (L) tercatat pada produksi berkawah. Pertahankan Xylene Baru (B) untuk eliminasi fisheye minyak/air."
                ),
                "impact": (
                    f"Xylene L: {_crater_pct(xyl_l)}% kawah ({xyl_l['total']} pcs)"
                    + (f" vs Xylene B: {_crater_pct(xyl_b)}% ({xyl_b['total']} pcs)" if xyl_b["total"] > 0 else "")
                ),
            }
        )

    # Upstream indicators
    tds_high_count = sum(
        1
        for p in pc_logs
        if p.get("station") == "WASHING"
        and (_to_float((p.get("metrics") or {}).get("tds_air_demin")) or 0) >= 100
    )
    pinpoint_count = sum(1 for lc in line_checks if int(lc.get("pre_paint_pinpoints") or 0) > 0)
    if tds_high_count > 0 or pinpoint_count > 0:
        patterns.append(
            {
                "factor": "Indikator Upstream (Washing & Sputtering)",
                "severity": "critical" if pinpoint_count > 0 else "warning",
                "finding": (
                    "Ditemukan penyimpangan upstream yang dapat memicu pinpoint/bekas air sebelum Pisau Cat."
                ),
                "impact": f"TDS Air Demin ≥100 ppm: {tds_high_count}x | Pre-paint pinpoint: {pinpoint_count}x",
            }
        )

    nk_band_rows = [
        {
            "band": label,
            "total": b["total"],
            "grade_a_pct": _grade_a_pct(b),
            "crater_de_pct": _crater_pct(b),
        }
        for label, b in nk_bands.items()
        if b["total"] > 0
    ]
    thickness_rows = [
        {
            "family": fam,
            "total": b["total"],
            "grade_a_pct": _grade_a_pct(b),
            "crater_de_pct": _crater_pct(b),
            "defect_c": b["c"],
        }
        for fam, b in sorted(thickness_map.items())
    ]

    if not patterns:
        patterns.append(
            {
                "factor": "Data Belum Cukup",
                "severity": "ok",
                "finding": "Tambahkan lebih banyak shift (Adonan, Line Cat, QC) agar mesin pola dapat membandingkan korelasi.",
                "impact": f"Total catatan first-pass saat ini: {len(fp_qcs)} baris",
            }
        )

    return {
        "patterns": patterns,
        "nk_bands": nk_band_rows,
        "thickness_breakdown": thickness_rows,
        "sample_counts": {
            "batches": len(batches),
            "line_checks": len(line_checks),
            "qc_first_pass_rows": len(fp_qcs),
            "process_control_logs": len(pc_logs),
        },
    }


def get_batch_comparison() -> Dict[str, Any]:
    """Compares Grade A% and Crater (D+E)% per Fenzi drum batch and Xylene lot, linked to CoA specs."""
    batches = list_paint_batches(limit=1000)
    qc_logs = list_qc_logs(limit=2000)
    paint_coas = {c["batch_no"].strip(): c for c in list_coas("PAINT", limit=500)}
    xylene_coas = {c["batch_no"].strip(): c for c in list_coas("XYLENE", limit=500)}

    batch_by_code = {b["kode_adonan"].strip(): b for b in batches if b.get("kode_adonan")}
    drum_stats: Dict[str, Dict[str, Any]] = defaultdict(
        lambda: {"mixes": set(), "xyl_130": [], "a": 0, "b": 0, "c": 0, "d": 0, "e": 0, "total": 0}
    )
    xyl_stats: Dict[Tuple[str, str], Dict[str, Any]] = defaultdict(
        lambda: {"mixes": set(), "a": 0, "b": 0, "c": 0, "d": 0, "e": 0, "total": 0}
    )

    for b in batches:
        drum = (b.get("drum_batch_no") or "Tanpa Batch").strip()
        kode = (b.get("kode_adonan") or "").strip()
        ds = drum_stats[drum]
        if kode:
            ds["mixes"].add(kode)
        pkg = _to_float(b.get("paint_batch_kg"))
        xl = _to_float(b.get("xylene_added_l"))
        if pkg and xl and pkg > 0:
            ds["xyl_130"].append((xl / pkg) * 130.0)

        xlot = (b.get("xylene_serial") or "Tanpa Seri").strip()
        xtype = (b.get("xylene_type") or "-").strip().upper()
        if kode:
            xyl_stats[(xlot, xtype)]["mixes"].add(kode)

    for q in qc_logs:
        if q.get("is_rework") or (q.get("qty_total") or 0) <= 0:
            continue
        raw_kode = (q.get("kode_adonan") or "").strip()
        batch = batch_by_code.get(raw_kode)
        if not batch and "→" in raw_kode:
            base = raw_kode.split("→")[0].strip()
            batch = batch_by_code.get(base)
        if not batch:
            continue

        drum = (batch.get("drum_batch_no") or "Tanpa Batch").strip()
        ds = drum_stats[drum]
        ds["a"] += int(q.get("qty_a") or 0)
        ds["b"] += int(q.get("qty_b") or 0)
        ds["c"] += int(q.get("qty_c") or 0)
        ds["d"] += int(q.get("qty_d") or 0)
        ds["e"] += int(q.get("qty_e") or 0)
        ds["total"] += int(q.get("qty_total") or 0)

        xlot = (batch.get("xylene_serial") or "Tanpa Seri").strip()
        xtype = (batch.get("xylene_type") or "-").strip().upper()
        xs = xyl_stats[(xlot, xtype)]
        xs["a"] += int(q.get("qty_a") or 0)
        xs["b"] += int(q.get("qty_b") or 0)
        xs["c"] += int(q.get("qty_c") or 0)
        xs["d"] += int(q.get("qty_d") or 0)
        xs["e"] += int(q.get("qty_e") or 0)
        xs["total"] += int(q.get("qty_total") or 0)

    paint_rows = []
    missing_coa_drums = []
    for drum, d in sorted(drum_stats.items()):
        coa = paint_coas.get(drum)
        if drum != "Tanpa Batch" and not coa:
            missing_coa_drums.append(drum)
        tot = d["total"]
        a_pct = round((d["a"] / tot) * 100, 1) if tot else 0.0
        good_pct = round(((d["a"] + d["b"]) / tot) * 100, 1) if tot else 0.0
        crater_pct = round(((d["d"] + d["e"]) / tot) * 100, 1) if tot else 0.0
        avg_xyl = round(sum(d["xyl_130"]) / len(d["xyl_130"]), 1) if d["xyl_130"] else None
        if tot == 0:
            verdict = "Belum ada QC"
        elif crater_pct <= 5 and a_pct >= 60:
            verdict = "Sangat Baik"
        elif crater_pct <= 15:
            verdict = "Cukup"
        else:
            verdict = "Perlu Cek"
        paint_rows.append(
            {
                "drum_batch_no": drum,
                "has_coa": bool(coa),
                "coa_fc4_sec": coa.get("fc4_viscosity_sec") if coa else None,
                "coa_solids_pct": coa.get("solids_pct") if coa else None,
                "coa_prod_date": coa.get("prod_date") if coa else None,
                "mix_count": len(d["mixes"]),
                "avg_xylene_per_130kg": avg_xyl,
                "first_pass_total": tot,
                "grade_a_pct": a_pct,
                "good_ab_pct": good_pct,
                "crater_de_pct": crater_pct,
                "verdict": verdict,
            }
        )

    xylene_rows = []
    for (xlot, xtype), x in sorted(xyl_stats.items()):
        coa = xylene_coas.get(xlot)
        tot = x["total"]
        xylene_rows.append(
            {
                "xylene_lot": xlot,
                "xylene_type": xtype,
                "has_coa": bool(coa),
                "coa_purity_pct": coa.get("purity_pct") if coa else None,
                "coa_moisture_pct": coa.get("moisture_pct") if coa else None,
                "mix_count": len(x["mixes"]),
                "first_pass_total": tot,
                "grade_a_pct": round((x["a"] / tot) * 100, 1) if tot else 0.0,
                "crater_de_pct": round(((x["d"] + x["e"]) / tot) * 100, 1) if tot else 0.0,
            }
        )

    with_qc = [r for r in paint_rows if r["first_pass_total"] > 0]
    parts = []
    if with_qc:
        best = max(with_qc, key=lambda r: (r["grade_a_pct"], -r["crater_de_pct"]))
        worst = min(with_qc, key=lambda r: (r["grade_a_pct"], -r["crater_de_pct"]))
        if best["drum_batch_no"] != worst["drum_batch_no"]:
            parts.append(
                f"Batch terbaik: {best['drum_batch_no']} (Grade A {best['grade_a_pct']}%, Kawah {best['crater_de_pct']}%) "
                f"vs terendah: {worst['drum_batch_no']} (Grade A {worst['grade_a_pct']}%, Kawah {worst['crater_de_pct']}%)."
            )
        else:
            parts.append(
                f"Baru 1 batch drum dengan QC ({best['drum_batch_no']}: Grade A {best['grade_a_pct']}%, Kawah {best['crater_de_pct']}%)."
            )
    else:
        parts.append("Belum ada data QC yang terhubung ke No. Batch Drum.")

    if missing_coa_drums:
        parts.append(
            f"CoA belum diunggah untuk batch drum: {', '.join(missing_coa_drums)}. Unggah lewat menu Perpustakaan CoA di tab Adonan."
        )

    return {
        "paint_drums": paint_rows,
        "xylene_lots": xylene_rows,
        "missing_coa_drums": missing_coa_drums,
        "insight": " ".join(parts),
    }


def seed_demo_data() -> Dict[str, Any]:
    """Idempotently seeds 22-12-2026 baseline + improved W53 trial for testing."""
    existing = list_paint_batches(prod_date="2026-12-22", limit=1)
    if existing:
        return {"status": "already_seeded", "message": "Data contoh 22-12-2026 sudah ada di database."}

    settings = get_settings()

    b1 = {
        "prod_date": "2026-12-22",
        "week_code": iso_week_code("2026-12-22"),
        "shift": "I",
        "kode_adonan": "26221226 A",
        "drum_batch_no": "263825",
        "drum_prod_date": "2026-09",
        "paint_color": "Fenzi AL-956 (Kuning Abu-abu)",
        "paint_batch_kg": 130.0,
        "xylene_added_l": 34.0,
        "xylene_type": "L",
        "xylene_serial": "00061/00069",
        "booth_temp_c": 31.0,
        "target_nk_sec": 24.0,
        "nk_raw_top": 138.2,
        "nk_raw_mid": 150.2,
        "nk_mix_top": 24.01,
        "nk_mix_mid": 24.02,
        "dipstick_sludge_ok": True,
        "rest_minutes": 10.0,
        "filtered_100_150_mesh": True,
        "notes": "Baseline 22-12-2026 Mix A (contoh)",
    }
    b1["alerts"] = evaluate_batch_alerts(b1)
    b1["status"] = "ALERT" if b1["alerts"] else "OK"
    insert_paint_batch(b1)

    b2 = {
        "prod_date": "2026-12-22",
        "week_code": iso_week_code("2026-12-22"),
        "shift": "I",
        "kode_adonan": "26221226 B",
        "drum_batch_no": "263825",
        "drum_prod_date": "2026-09",
        "paint_color": "Fenzi AL-956 (Kuning Abu-abu)",
        "paint_batch_kg": 130.0,
        "xylene_added_l": 36.0,
        "xylene_type": "B",
        "booth_temp_c": 32.0,
        "target_nk_sec": 24.0,
        "nk_mix_top": 23.15,
        "nk_mix_mid": 23.10,
        "dipstick_sludge_ok": True,
        "rest_minutes": 12.0,
        "filtered_100_150_mesh": True,
        "notes": "Baseline 22-12-2026 Mix B (contoh)",
    }
    b2["alerts"] = evaluate_batch_alerts(b2)
    b2["status"] = "ALERT" if b2["alerts"] else "OK"
    insert_paint_batch(b2)

    demo_lines = [
        ("08:00-09:00", "26221226 A", False, 8.0, 31.0, 56.0, 24.0, 24.9, 0.0, "L", 0, 74.0, "NG"),
        ("09:00-10:00", "26221226 A→B", True, 4.0, 32.5, 54.0, 23.1, 23.4, 0.0, "B", 0, 73.0, "NG"),
        ("10:00-11:00", "26221226 B", False, 0.0, 30.0, 49.0, 24.2, 24.8, 0.0, "B", 0, 69.0, "OK"),
        ("11:00-12:00", "26221226 B", False, 0.0, 29.0, 48.0, 24.5, 25.0, 0.0, "B", 0, 68.5, "OK"),
    ]
    for hs, ka, tr, pails, temp, rh, nkt, nkb, xtop, xt, pp, ch4, cs in demo_lines:
        lc = {
            "prod_date": "2026-12-22",
            "week_code": iso_week_code("2026-12-22"),
            "shift": "I",
            "hour_slot": hs,
            "kode_adonan": ka,
            "is_transition": tr,
            "pails_loaded_tong": pails,
            "liters_loaded_tong": pails * float(settings["pail_liters"]),
            "booth_temp_c": temp,
            "booth_rh_pct": rh,
            "nk_tong_sec": nkt,
            "nk_bak_sec": nkb,
            "target_nk_sec": 24.0,
            "xylene_topup_l": xtop,
            "xylene_type": xt,
            "pre_paint_pinpoints": pp,
            "oven_ch4_temp_c": ch4,
            "curtain_status": cs,
        }
        lc["alerts"] = evaluate_line_alerts(lc, settings)
        insert_line_check(lc)

    demo_qcs = [
        ("08:00-09:00", "C 2 48x20", "26221226 A", 0, 0, 14, 33, 6, 0, {"Sompel": 2, "Baret Luar": 12}),
        ("08:00-09:00", "C 2 48x36", "26221226 A", 0, 7, 0, 82, 31, 0, {}),
        ("09:00-10:00", "C 2 48x36", "26221226 A→B", 0, 0, 0, 45, 31, 0, {}),
        ("09:00-10:00", "C 2 48x20", "26221226 A→B", 0, 0, 12, 9, 7, 0, {"Baret Luar": 10, "Bintik": 1, "Bekas Air": 1}),
        ("10:00-11:00", "C 2 48x20", "26221226 B", 0, 0, 3, 1, 0, 0, {"Baret Luar": 3}),
        ("11:00-12:00", "C 2 48x36", "26221226 B", 0, 0, 1, 9, 0, 0, {"Baret Dalam": 1}),
    ]
    for hs, sku, ka, qa, qb, qc_c, qd, qe, qp, bd in demo_qcs:
        ql = {
            "prod_date": "2026-12-22",
            "week_code": iso_week_code("2026-12-22"),
            "shift": "I",
            "hour_slot": hs,
            "sku": sku,
            "kode_adonan": ka,
            "is_rework": False,
            "qty_a": qa,
            "qty_b": qb,
            "qty_c": qc_c,
            "qty_d": qd,
            "qty_e": qe,
            "qty_pecah": qp,
            "qty_total": qa + qb + qc_c + qd + qe + qp,
            "defect_c_breakdown": bd,
            "pre_paint_pinpoint_check": "Tidak",
            "problem_note": "Lonjakan kawah D/E" if qd + qe > 10 else "",
        }
        ql["alerts"] = evaluate_qc_alerts(ql)
        insert_qc_log(ql)

    pc_metrics = {"suhu_air_citrun": 82.0, "tds_air_demin": 115.0, "ph_air_demin": 7.1, "ph_air_sabun": 8.2, "tds_air_sabun": 220.0}
    insert_process_control(
        {
            "prod_date": "2026-12-22",
            "week_code": iso_week_code("2026-12-22"),
            "shift": "I",
            "hour_slot": "08:00-09:00",
            "station": "WASHING",
            "metrics": pc_metrics,
            "out_of_spec": evaluate_process_control("WASHING", pc_metrics),
            "issue_note": "Contoh cek TDS air demin sedikit tinggi",
        }
    )

    b3 = {
        "prod_date": "2026-12-29",
        "week_code": iso_week_code("2026-12-29"),
        "shift": "I",
        "kode_adonan": "26291226 A",
        "drum_batch_no": "264017",
        "drum_prod_date": "2026-11",
        "paint_color": "Fenzi AL-956 (Dark Grey)",
        "paint_batch_kg": 130.0,
        "xylene_added_l": 12.5,
        "xylene_type": "B",
        "booth_temp_c": 27.5,
        "target_nk_sec": 28.0,
        "nk_mix_top": 28.1,
        "nk_mix_mid": 28.0,
        "dipstick_sludge_ok": True,
        "rest_minutes": 15.0,
        "filtered_100_150_mesh": True,
        "notes": "Simulasi minggu uji sesuai SOP (contoh)",
    }
    b3["alerts"] = evaluate_batch_alerts(b3)
    b3["status"] = "OK" if not b3["alerts"] else "ALERT"
    insert_paint_batch(b3)

    lc_imp = {
        "prod_date": "2026-12-29",
        "week_code": iso_week_code("2026-12-29"),
        "shift": "I",
        "hour_slot": "08:00-09:00",
        "kode_adonan": "26291226 A",
        "is_transition": False,
        "pails_loaded_tong": 8.0,
        "liters_loaded_tong": 8.0 * float(settings["pail_liters"]),
        "booth_temp_c": 27.5,
        "booth_rh_pct": 45.0,
        "nk_tong_sec": 28.0,
        "nk_bak_sec": 28.3,
        "target_nk_sec": 28.0,
        "xylene_topup_l": 0.0,
        "xylene_type": "B",
        "pre_paint_pinpoints": 0,
        "oven_ch4_temp_c": 68.0,
        "curtain_status": "OK",
    }
    lc_imp["alerts"] = evaluate_line_alerts(lc_imp, settings)
    insert_line_check(lc_imp)

    ql_imp = {
        "prod_date": "2026-12-29",
        "week_code": iso_week_code("2026-12-29"),
        "shift": "I",
        "hour_slot": "08:00-09:00",
        "sku": "C 2 48x36",
        "kode_adonan": "26291226 A",
        "is_rework": False,
        "qty_a": 92,
        "qty_b": 16,
        "qty_c": 4,
        "qty_d": 3,
        "qty_e": 0,
        "qty_pecah": 0,
        "qty_total": 115,
        "defect_c_breakdown": {"Baret Luar": 3, "Sompel": 1},
        "pre_paint_pinpoint_check": "Tidak",
    }
    ql_imp["alerts"] = evaluate_qc_alerts(ql_imp)
    insert_qc_log(ql_imp)

    insert_solved_case(
        {
            "prod_date": "2026-12-29",
            "shift": "I",
            "symptom_category": "Kawah (Solvent-Pop)",
            "sku": "C 2 48x36",
            "kode_adonan": "26291226 A",
            "root_cause": "Over-dilution 34–36 L Xylene (termasuk Xylene Lama L) pada batch 130 kg + RH >54% + rest <15 mnt",
            "action_taken": "Koreksi dosis ke 12.5 L Xylene Baru (B), rest de-aeration 15 mnt, target NK 28 dtk, jaga Ch.4 ≤ 70°C",
            "result_evaluation": "Kawah (D+E) turun tajam dari 80.5% menjadi 2.6% dan Grade A naik ke 80.0% (simulasi W53)",
            "crater_before_pct": 80.5,
            "crater_after_pct": 2.6,
        }
    )

    update_settings({"active_kode_adonan": "26221226 B"})
    return {"status": "seeded", "message": "Data contoh 22-12-2026 & simulasi W53 berhasil dimuat."}
