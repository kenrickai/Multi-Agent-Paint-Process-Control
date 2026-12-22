import os
from pathlib import Path
from typing import Any, Dict, List, Optional

KNOWLEDGE_DIR = Path(__file__).resolve().parent.parent / "knowledge"

CORE_KNOWLEDGE_FILES = [
    "sop_al956_002.md",
    "fenzi_al956_tds_coa.md",
    "forms_and_qc_grading.md",
    "process_control_line_specs.md",
]


def _load_knowledge() -> str:
    parts = []
    loaded = set()

    for filename in CORE_KNOWLEDGE_FILES:
        path = KNOWLEDGE_DIR / filename
        if path.exists():
            parts.append(path.read_text(encoding="utf-8"))
            loaded.add(path.name)

    if KNOWLEDGE_DIR.exists():
        for path in sorted(KNOWLEDGE_DIR.glob("*.md")):
            if path.name not in loaded:
                parts.append(path.read_text(encoding="utf-8"))
                loaded.add(path.name)

    return "\n\n---\n\n".join(parts)


def _local_rule_engine_answer(question: str, analytics_context: Optional[Dict[str, Any]]) -> str:
    """Produces a structured Bahasa Indonesia diagnostic answer from stitched SQLite data."""
    if not analytics_context:
        return (
            "Belum ada ringkasan data shift yang tersedia. "
            "Silakan input data di tab Adonan, Line Cat, QC, atau klik 'Muat Data Contoh' di tab Analisis.\n\n"
            "(Mode lokal aktif — atur GCP_PROJECT_ID untuk mengaktifkan Gemini AI penuh.)"
        )

    shift_sum = analytics_context.get("shift_summary") or {}
    weekly = analytics_context.get("weekly_trials") or {}
    kpis = shift_sum.get("kpis") or {}
    fp = kpis.get("first_pass") or {}
    suggestions = shift_sum.get("suggestions") or []
    oos_items = shift_sum.get("process_oos") or []
    top_skus = shift_sum.get("top_crater_skus") or []

    lines: List[str] = [
        f"Analisis Data Mirror Line ({shift_sum.get('prod_date') or 'Semua Tanggal'}"
        + (f", Shift {shift_sum['shift']}" if shift_sum.get("shift") else "")
        + ")",
        "",
        f"1. Ringkasan Kualitas First-Pass: Total {fp.get('total', 0)} pcs | "
        f"Grade A: {fp.get('a', 0)} ({kpis.get('grade_a_pct', 0)}%) | "
        f"Good A+B: {kpis.get('good_ab_pct', 0)}% | "
        f"Kawah D+E: {fp.get('d', 0) + fp.get('e', 0)} ({kpis.get('crater_de_pct', 0)}%).",
        f"2. Kondisi Line Cat: Target NK {shift_sum.get('target_nk_sec', '-')} dtk | "
        f"Rata-rata NK Bak: {kpis.get('avg_nk_bak') or '-'} dtk "
        f"(min {kpis.get('min_nk_bak') or '-'}, maks {kpis.get('max_nk_bak') or '-'}) | "
        f"Suhu Booth: {kpis.get('avg_booth_temp') or '-'}°C | RH: {kpis.get('avg_booth_rh') or '-'}%.",
    ]

    if top_skus:
        sku_txt = ", ".join(f"{x['sku']} ({x['qty']} pcs)" for x in top_skus[:3])
        lines.append(f"3. SKU Paling Banyak Kawah: {sku_txt}.")

    if oos_items:
        lines.append(f"4. Penyimpangan Form Process Control ({len(oos_items)} temuan): " + " ; ".join(oos_items[:3]))

    if suggestions:
        lines.append("")
        lines.append("Saran Tindakan Prioritas:")
        for s in suggestions[:4]:
            icon = "[KRITIS]" if s["severity"] == "critical" else ("[WASPADA]" if s["severity"] == "warning" else "[OK]")
            lines.append(f"- {icon} {s['title']}: {s['detail']}")

    rec = weekly.get("recommendation")
    if rec:
        lines.append("")
        lines.append(f"Rekomendasi Target NK Mingguan: {rec}")

    q_lower = question.lower()
    if "oven" in q_lower:
        lines.append("")
        lines.append(
            "Catatan Penting Oven: Form Process Control mencatat 210–235°C (Group 1–10), "
            "sedangkan SOP-PRD-AL956-002 menulis Ch.1–3 OFF, Ch.4: 65–70°C, Ch.7–10: 140–145°C. "
            "Mohon verifikasi apakah angka tersebut adalah setpoint heater atau suhu permukaan kaca (risiko solvent-pop)."
        )

    lines.append("")
    lines.append(
        "(Catatan: Dijawab oleh mesin analisis lokal dari database SQLite. "
        "Tambahkan GCP_PROJECT_ID di environment untuk mengaktifkan Gemini AI penuh.)"
    )
    return "\n".join(lines)


def ask_qc_agent(
    question: str,
    recent_logs: List[Dict[str, Any]],
    analytics_context: Optional[Dict[str, Any]] = None,
) -> str:
    """Answers shop-floor QC questions using Vertex AI Gemini (or smart local rule engine)."""
    knowledge_text = _load_knowledge()
    project_id = os.getenv("GCP_PROJECT_ID")
    location = os.getenv("GCP_LOCATION", "asia-southeast2")

    system_prompt = f"""You are the Mirror Line QC Engineering Agent for PT. Intan Safety Glass.
Answer concisely, practically, and clearly in Bahasa Indonesia (unless the user asks in English).
Ground every statement strictly in the SOP, Fenzi TDS/CoA, shop-floor forms (FRM-PM-01, FRM-PM-03, FRM-QCC-04), FORM PROCESS CONTROL (6 stations), QC grading rules (A/B/C/D/E), stitched analytics context, and recent telemetry logs below.
When viscosity or crater issues (Grades D/E) are reported:
- Always cross-check actual NK-2 viscosity against BOTH the weekly target and SOP-PRD-AL956-002 limits.
- Check pre-paint pinpoints (and Washer TDS/pH) before adjusting paint formulation.
- Check Xylene dosing (130 kg max 15.5 L; 80 kg max 9.5 L) and Xylene type (B=Baru vs L=Lama).
- Remember line constants: 1 pail = 17 L, Tong Kecil = 8 pail (136 L), Bak Cat = 12 pail (204 L), Pisau Cat → QC = 3–4 menit.
- Flag the Oven temperature conflict between FORM PROCESS CONTROL (210–235°C) and SOP-PRD-AL956-002 (65–145°C) whenever oven/flash-off is relevant.

{knowledge_text}

Stitched Analytics Context:
{analytics_context or {}}

Recent Raw Telemetry Logs (last {len(recent_logs)} entries):
{recent_logs}
"""

    if project_id:
        try:
            import vertexai
            from vertexai.generative_models import GenerativeModel

            vertexai.init(project=project_id, location=location)
            model = GenerativeModel("gemini-2.5-flash")
            response = model.generate_content(f"{system_prompt}\n\nPertanyaan: {question}")
            return response.text
        except Exception as e:
            fallback = _local_rule_engine_answer(question, analytics_context)
            return f"[Vertex AI fallback: {e}]\n\n{fallback}"

    return _local_rule_engine_answer(question, analytics_context)
