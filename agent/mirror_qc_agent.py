import base64
import json
import os
import urllib.error
import urllib.request
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

PROJECT_DIR = Path(__file__).resolve().parent.parent
KNOWLEDGE_DIR = PROJECT_DIR / "knowledge"


def _load_dotenv() -> None:
    """Lightweight stdlib .env loader; only fills unset/empty vars so saved keys activate immediately."""
    env_path = PROJECT_DIR / ".env"
    if not env_path.exists():
        return
    try:
        for raw_line in env_path.read_text(encoding="utf-8").splitlines():
            line = raw_line.strip()
            if not line or line.startswith("#") or "=" not in line:
                continue
            key, val = line.split("=", 1)
            key = key.strip()
            val = val.strip()
            if len(val) >= 2 and val[0] == val[-1] and val[0] in ("'", '"'):
                val = val[1:-1]
            if key and val and not os.getenv(key):
                os.environ[key] = val
    except Exception:
        pass


_load_dotenv()

CORE_KNOWLEDGE_FILES = [
    "sop_al956_002.md",
    "fenzi_al956_tds_coa.md",
    "forms_and_qc_grading.md",
    "process_control_line_specs.md",
    "sputtering_and_washing_playbook.md",
    "curtain_coating_paint_science.md",
    "paint_booth_equipment_layout.md",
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


def scan_coa_document(file_bytes: bytes, mime_type: str, filename: str = "") -> Dict[str, Any]:
    """Reads a Paint or Xylene CoA PDF/image via Gemini API and extracts structured fields."""
    allowed = {"image/jpeg", "image/png", "image/webp", "application/pdf"}
    mt = (mime_type or "").split(";")[0].strip().lower()
    if mt == "image/jpg":
        mt = "image/jpeg"
    if mt not in allowed:
        raise ValueError(f"Format file tidak didukung: {mime_type or 'unknown'}. Gunakan PDF, JPG, PNG, atau WEBP.")
    if len(file_bytes) > 15 * 1024 * 1024:
        raise ValueError("Ukuran file maksimal 15 MB.")

    if not os.getenv("GEMINI_API_KEY"):
        _load_dotenv()
    api_key = os.getenv("GEMINI_API_KEY")
    if not api_key:
        return {
            "status": "no_api_key",
            "extracted": {},
            "message": "GEMINI_API_KEY belum diatur di file .env. Anda tetap bisa mengisi data CoA secara manual di bawah.",
        }

    model_name = os.getenv("GEMINI_MODEL", "gemini-2.5-flash")
    prompt = (
        "You are an expert chemical CoA (Certificate of Analysis) reader for a mirror factory "
        "using Fenzi Duralux AL-956 paint and Pure Xylene thinner.\n"
        f"Filename: {filename}\n"
        "Extract the document into a single JSON object with EXACTLY these keys (use null if not present):\n"
        "- material_type: 'PAINT' or 'XYLENE'\n"
        "- batch_no: string (batch/lot/serial number)\n"
        "- supplier: string\n"
        "- product_name: string\n"
        "- prod_date: string (YYYY-MM-DD or YYYY-MM if partial)\n"
        "- inspection_date: string (YYYY-MM-DD if present)\n"
        "- fc4_viscosity_sec: number (Ford Cup #4 / NK viscosity in seconds at 25C)\n"
        "- solids_pct: number (solids content % by weight)\n"
        "- density_kg_l: number (density in kg/L or g/cm3)\n"
        "- purity_pct: number (purity % for Xylene)\n"
        "- moisture_pct: number (water/moisture % if listed)\n"
        "- qc_result: string ('PASS' or 'FAIL' if stated)\n"
        "- notes: string (short summary of any other notable spec/expiry date)\n"
        "Return JSON only."
    )
    b64 = base64.b64encode(file_bytes).decode("ascii")
    body = {
        "contents": [
            {
                "role": "user",
                "parts": [
                    {"text": prompt},
                    {"inline_data": {"mime_type": mt, "data": b64}},
                ],
            }
        ],
        "generationConfig": {"temperature": 0.0, "responseMimeType": "application/json"},
    }
    try:
        url = f"https://generativelanguage.googleapis.com/v1beta/models/{model_name}:generateContent?key={api_key}"
        req = urllib.request.Request(
            url,
            data=json.dumps(body).encode("utf-8"),
            headers={"Content-Type": "application/json"},
            method="POST",
        )
        with urllib.request.urlopen(req, timeout=45) as resp:
            data = json.loads(resp.read().decode("utf-8"))
        raw_text = data["candidates"][0]["content"]["parts"][0]["text"].strip()
        if raw_text.startswith("```"):
            raw_text = raw_text.strip("`").lstrip("json").strip()
        extracted = json.loads(raw_text)
        if not isinstance(extracted, dict):
            extracted = {}
        return {
            "status": "ok",
            "extracted": extracted,
            "message": "Data CoA berhasil dibaca oleh Gemini. Silakan periksa lalu klik Simpan CoA.",
        }
    except Exception as e:
        return {
            "status": "error",
            "extracted": {},
            "message": f"Gagal membaca CoA dengan Gemini: {e}. Silakan isi manual.",
        }


def _call_llm(system_instruction: str, user_prompt: str) -> Tuple[Optional[str], str]:
    """Tries GEMINI_API_KEY first, then Vertex AI (GCP_PROJECT_ID), else returns local mode."""
    if not os.getenv("GEMINI_API_KEY"):
        _load_dotenv()
    model_name = os.getenv("GEMINI_MODEL", "gemini-2.5-flash")
    api_key = os.getenv("GEMINI_API_KEY")

    if api_key:
        try:
            url = f"https://generativelanguage.googleapis.com/v1beta/models/{model_name}:generateContent?key={api_key}"
            body = {
                "system_instruction": {"parts": [{"text": system_instruction}]},
                "contents": [{"role": "user", "parts": [{"text": user_prompt}]}],
                "generationConfig": {"temperature": 0.2},
            }
            req = urllib.request.Request(
                url,
                data=json.dumps(body).encode("utf-8"),
                headers={"Content-Type": "application/json"},
                method="POST",
            )
            with urllib.request.urlopen(req, timeout=30) as resp:
                data = json.loads(resp.read().decode("utf-8"))
            text = data["candidates"][0]["content"]["parts"][0]["text"]
            return text, "gemini_api"
        except Exception as e:
            return f"[Gemini API fallback: {e}]", "local_multi_agent"

    project_id = os.getenv("GCP_PROJECT_ID")
    location = os.getenv("GCP_LOCATION", "asia-southeast2")
    if project_id:
        try:
            import vertexai
            from vertexai.generative_models import GenerativeModel

            vertexai.init(project=project_id, location=location)
            model = GenerativeModel(model_name)
            response = model.generate_content(f"{system_instruction}\n\n{user_prompt}")
            return response.text, "vertex_ai"
        except Exception as e:
            return f"[Vertex AI fallback: {e}]", "local_multi_agent"

    return None, "local_multi_agent"


def _analyze_sputter_washing(analytics_context: Dict[str, Any]) -> Dict[str, Any]:
    """Deterministic specialist pre-diagnostic for Washing & 7-Chamber Aluminum Sputtering."""
    shift_sum = analytics_context.get("shift_summary") or {}
    timeline = shift_sum.get("timeline") or []
    oos = shift_sum.get("process_oos") or []
    top_defects = shift_sum.get("top_defects_c") or []

    findings: List[str] = []
    risk = "RENDAH"

    pinpoints_total = sum(int(t.get("pre_paint_pinpoints") or 0) for t in timeline)
    if pinpoints_total > 0:
        risk = "TINGGI"
        findings.append(
            f"Terdeteksi {pinpoints_total} pre-paint pinpoint sebelum Pisau Cat — fokus utama pada Station Washing "
            "(TDS/pH Air Demin, air knife) & target Al (arcing/spatter >350 V). JANGAN ubah racikan cat dulu."
        )

    washing_oos = [x for x in oos if "WASHING" in x.upper()]
    chamber_oos = [x for x in oos if "CHAMBER" in x.upper()]
    if washing_oos:
        risk = "TINGGI" if any("TDS" in w.upper() for w in washing_oos) else ("SEDANG" if risk == "RENDAH" else risk)
        findings.append("Penyimpangan Station Washing: " + " | ".join(washing_oos[:3]))
    if chamber_oos:
        risk = "TINGGI"
        findings.append("Penyimpangan Station Chamber Sputtering Al: " + " | ".join(chamber_oos[:3]))

    scratch_defects = [d for d in top_defects if "BARET" in d["defect"].upper() or "BEKAS AIR" in d["defect"].upper()]
    if scratch_defects:
        if risk == "RENDAH":
            risk = "SEDANG"
        dtxt = ", ".join(f"{d['defect']} ({d['qty']} pcs)" for d in scratch_defects)
        findings.append(
            f"Defect C terkait upstream: {dtxt}. Verifikasi Setting Ketinggian Sikat setelah ganti tebal kaca "
            "(C 2/3/4/5) serta karpet gosok manual & air bilas demin."
        )

    if not findings:
        findings.append(
            "Tidak ada tanda kuat masalah upstream (pre-paint pinpoint = 0 dan belum ada OOS kritikal Washing/Chamber)."
        )

    summary = (
        "Risiko upstream tinggi — investigasi Washing & Sputtering Al sebelum ubah cat."
        if risk == "TINGGI"
        else ("Perlu pengecekan ringan pada Washing/Sikat." if risk == "SEDANG" else "Upstream Washing & Sputtering Al terlihat stabil.")
    )
    return {
        "role": "Spesialis Washing & Sputtering Al",
        "risk": risk,
        "summary": summary,
        "findings": findings,
    }


def _analyze_paint_oven(analytics_context: Dict[str, Any]) -> Dict[str, Any]:
    """Deterministic specialist pre-diagnostic for Fenzi AL-956 Curtain Coating & Oven."""
    shift_sum = analytics_context.get("shift_summary") or {}
    kpis = shift_sum.get("kpis") or {}
    fp = kpis.get("first_pass") or {}
    timeline = shift_sum.get("timeline") or []
    suggestions = shift_sum.get("suggestions") or []
    oos = shift_sum.get("process_oos") or []
    patterns = (analytics_context.get("patterns") or {}).get("patterns") or []

    findings: List[str] = []
    risk = "RENDAH"
    mechanisms: List[str] = []

    crater_cnt = int(fp.get("d") or 0) + int(fp.get("e") or 0)
    crater_pct = float(kpis.get("crater_de_pct") or 0.0)
    avg_nk = kpis.get("avg_nk_bak")
    avg_rh = kpis.get("avg_booth_rh")
    avg_temp = kpis.get("avg_booth_temp")

    has_over_dil = any("OVER-DILUT" in (s.get("title", "") + s.get("detail", "")).upper() for s in suggestions) or any(
        "OVER-DILUT" in (p.get("factor", "") + p.get("finding", "")).upper() for p in patterns
    )
    has_reused_x = any("XYLENE LAMA" in (s.get("title", "")).upper() for s in suggestions)
    has_oven_hot = any((t.get("oven_ch4_temp_c") or 0) > 70 for t in timeline) or any("OVEN" in x.upper() for x in oos)
    has_ng_curtain = any(any("TIRAI / BUSA NG" in a.upper() for a in (t.get("alerts") or [])) for t in timeline)

    if has_over_dil:
        risk = "TINGGI"
        mechanisms.append("Solvent-Pop (Kawah Didih Pelarut)")
        findings.append(
            "Dosis Xylene melewati batas SOP-PRD-AL956-002 (maks. 15.5 L/130 kg). "
            "Pelarut berlebih pada single-coat AL-956 memicu solvent-pop di oven."
        )
    if has_reused_x or (avg_rh is not None and avg_rh > 50):
        risk = "TINGGI" if crater_cnt > 10 else ("SEDANG" if risk == "RENDAH" else risk)
        mechanisms.append("Surface-Tension / Fisheye (Minyak-Kelembapan)")
        reasons = []
        if has_reused_x:
            reasons.append("pemakaian Xylene Lama (L)")
        if avg_rh is not None and avg_rh > 50:
            reasons.append(f"RH ruang cat tinggi ({avg_rh}% > 50%)")
        findings.append("Risiko kawah fisheye akibat " + " & ".join(reasons) + ".")
    if has_ng_curtain:
        if risk == "RENDAH":
            risk = "SEDANG"
        mechanisms.append("Gelembung Udara / Busa (Air-Bubble Pinhole)")
        findings.append(
            "Tirai/busa NG tercatat — periksa rest de-aeration (15 mnt drum, 10 mnt Tong, 5 mnt Bak), "
            "pipa tuang tercelup 30–50 mm, dan filter 100–150 mesh."
        )
    if has_oven_hot:
        if risk == "RENDAH":
            risk = "SEDANG"
        findings.append(
            "Catatan Oven: Display heater Form Process Control (210–235°C) ≠ suhu permukaan kaca SOP (Ch.4 ≤70°C). "
            "Ukur suhu permukaan kaca keluar flash-off dengan IR gun & pastikan Ex Oven 1–4 aktif."
        )

    if avg_nk is not None and avg_nk < 25:
        if risk == "RENDAH":
            risk = "SEDANG"
        findings.append(
            f"Rata-rata NK Bak {avg_nk} dtk (<25 dtk). Pada suhu booth {avg_temp or '-'}°C, "
            "risiko tirai terlalu tipis/pecah dan solvent-pop meningkat."
        )

    transitions = [t for t in timeline if t.get("is_transition")]
    if transitions:
        findings.append(
            f"Terdapat {len(transitions)} jam transisi A→B. Dengan kapasitas sistem 340 L (Tong 8 + Bak 12 pail @17 L), "
            "pisahkan jam transisi ini saat mengevaluasi target NK mingguan."
        )

    if crater_cnt > 10:
        risk = "TINGGI"
        findings.insert(0, f"Kawah (D+E) = {crater_cnt} pcs ({crater_pct}%). Melewati ambang eskalasi >10 pcs/jam.")

    if has_ng_curtain or has_reused_x or crater_cnt > 10:
        findings.append(
            "Cek Peralatan Fisik (dari video line): pastikan kedua bilah mixer vertikal twin-blade terendam agar tidak "
            "menarik gelembung, periksa kerak di ember transfer 17 L & saringan 100–150 mesh, cek kebocoran udara/residu di "
            "selang fleksibel bergelombang (corrugated hose), serta jauhkan drum/Tong Kecil dari hembusan panas unit Daikin di luar booth AC."
        )

    if not findings:
        findings.append("Parameter cat AL-956, viskositas NK-2, RH, dan oven terlihat berada dalam koridor normal.")

    likely_mechanism = " + ".join(mechanisms) if mechanisms else "Belum terindikasi kuat"
    summary = (
        f"Risiko cat/oven {risk.lower()} — dugaan mekanisme utama: {likely_mechanism}."
        if mechanisms
        else f"Risiko cat/oven {risk.lower()}."
    )
    return {
        "role": "Spesialis Cat AL-956 & Oven",
        "risk": risk,
        "likely_mechanism": likely_mechanism,
        "summary": summary,
        "findings": findings,
    }


def _match_solved_cases(question: str, analytics_context: Dict[str, Any]) -> List[Dict[str, Any]]:
    cases = analytics_context.get("solved_cases") or []
    if not cases:
        return []
    q_words = [w for w in question.lower().replace(",", " ").replace("?", " ").split() if len(w) >= 3]
    scored = []
    for c in cases:
        blob = " ".join(
            str(c.get(k) or "") for k in ("symptom_category", "sku", "root_cause", "action_taken", "result_evaluation")
        ).lower()
        score = sum(1 for w in q_words if w in blob)
        if score > 0 or "kawah" in blob:
            scored.append((score, c))
    scored.sort(key=lambda x: x[0], reverse=True)
    return [c for _, c in scored[:3]]


def _format_local_lead_answer(
    question: str,
    analytics_context: Dict[str, Any],
    sputter_diag: Dict[str, Any],
    paint_diag: Dict[str, Any],
    matched_cases: List[Dict[str, Any]],
) -> str:
    shift_sum = analytics_context.get("shift_summary") or {}
    weekly = analytics_context.get("weekly_trials") or {}
    patterns = (analytics_context.get("patterns") or {}).get("patterns") or []
    kpis = shift_sum.get("kpis") or {}
    fp = kpis.get("first_pass") or {}

    lines = [
        f"RINGKASAN LEAD QC ENGINEER — PT. Intan Safety Glass ({shift_sum.get('prod_date') or 'Semua Tanggal'}"
        + (f", Shift {shift_sum['shift']}" if shift_sum.get("shift") else "")
        + ")",
        f"First-Pass: {fp.get('total', 0)} pcs | Grade A: {kpis.get('grade_a_pct', 0)}% | "
        f"Good A+B: {kpis.get('good_ab_pct', 0)}% | Kawah D+E: {fp.get('d', 0) + fp.get('e', 0)} pcs ({kpis.get('crater_de_pct', 0)}%)",
        "",
        f"1) {sputter_diag['role']} [Risiko: {sputter_diag['risk']}]",
    ]
    for f in sputter_diag["findings"][:3]:
        lines.append(f"   • {f}")

    lines.append("")
    lines.append(
        f"2) {paint_diag['role']} [Risiko: {paint_diag['risk']}] — Dugaan: {paint_diag['likely_mechanism']}"
    )
    for f in paint_diag["findings"][:4]:
        lines.append(f"   • {f}")

    if patterns:
        lines.append("")
        lines.append("3) Pola Data Historis:")
        for p in patterns[:3]:
            lines.append(f"   • {p['factor']}: {p['impact']}")

    if matched_cases:
        lines.append("")
        lines.append("4) Memori Kasus Terselesaikan yang Relevan:")
        for c in matched_cases[:2]:
            lines.append(
                f"   • [{c.get('prod_date')}] {c.get('symptom_category')}: {c.get('action_taken')} "
                f"→ {c.get('result_evaluation') or ''}"
            )

    if weekly.get("recommendation"):
        lines.append("")
        lines.append(f"5) Rekomendasi Target NK Mingguan:\n   {weekly['recommendation']}")

    batch_comp = analytics_context.get("batch_comparison") or {}
    if batch_comp.get("insight"):
        lines.append("")
        lines.append(f"6) Perbandingan Batch Drum & CoA:\n   {batch_comp['insight']}")

    lines.append("")
    lines.append(
        "(Mode Multi-Agent Lokal aktif. Isi GEMINI_API_KEY atau GCP_PROJECT_ID di .env untuk analisis penalaran Gemini AI penuh.)"
    )
    return "\n".join(lines)


def run_multi_agent_analysis(
    question: str,
    recent_logs: List[Dict[str, Any]],
    analytics_context: Optional[Dict[str, Any]] = None,
) -> Dict[str, Any]:
    """Coordinates 2 domain specialists + statistical patterns + solved-case memory + Lead QC Engineer."""
    ctx = analytics_context or {}
    sputter_diag = _analyze_sputter_washing(ctx)
    paint_diag = _analyze_paint_oven(ctx)
    matched_cases = _match_solved_cases(question, ctx)

    knowledge_text = _load_knowledge()
    system_instruction = f"""You are the Lead QC Engineering Coordinator for PT. Intan Safety Glass (Aluminum Magnetron Sputtering Mirror Line + Single-Coat Fenzi Duralux AL-956 Paint).
Reply clearly, concisely, and practically in Bahasa Indonesia (unless the user writes in English).
Ground every conclusion strictly in the knowledge playbooks, specialist diagnostics, statistical patterns, solved-case memory, and telemetry below.
Always distinguish:
- Upstream Washing / Aluminum Sputtering defects (pre-paint pinpoints, Demin TDS >= 100 ppm, vacuum leaks, Al target arcing > 350 V, brush height for C 2/3/4/5).
- Paint / Curtain Coater / Oven defects (Fisheye from Xylene L/RH > 50%, Solvent-Pop from over-dilution > 15.5 L/130 kg or flash-off glass > 70°C, Air-Bubble pinhole from skipped rest, Curtain break).
- Remember confirmed Oven fact: FORM PROCESS CONTROL (210–235°C) = IR heater display setpoint; SOP (65–145°C) = actual glass surface temperature.
- Remember tank constants: 1 pail = 17 L, Tong Kecil = 8 pail (136 L), Bak Cat = 12 pail (204 L), Pisau Cat → QC = 3–4 menit.

{knowledge_text}
"""
    user_prompt = (
        f"Pertanyaan: {question}\n\n"
        f"Diagnosa Spesialis Washing & Sputtering Al:\n{json.dumps(sputter_diag, ensure_ascii=False)}\n\n"
        f"Diagnosa Spesialis Cat AL-956 & Oven:\n{json.dumps(paint_diag, ensure_ascii=False)}\n\n"
        f"Pola Data Statistik:\n{json.dumps(ctx.get('patterns') or {}, ensure_ascii=False)}\n\n"
        f"Scorecard Mingguan:\n{json.dumps(ctx.get('weekly_trials') or {}, ensure_ascii=False)}\n\n"
        f"Perbandingan Batch Drum & Lot Xylene (CoA):\n{json.dumps(ctx.get('batch_comparison') or {}, ensure_ascii=False)}\n\n"
        f"Memori Kasus Terselesaikan:\n{json.dumps(matched_cases, ensure_ascii=False)}\n\n"
        f"Ringkasan Shift:\n{json.dumps(ctx.get('shift_summary') or {}, ensure_ascii=False)}\n\n"
        f"Log Telemetry Terbaru ({len(recent_logs)} baris):\n{json.dumps(recent_logs, ensure_ascii=False)}"
    )

    llm_text, mode = _call_llm(system_instruction, user_prompt)
    if llm_text and mode in ("gemini_api", "vertex_ai"):
        answer = llm_text
    else:
        local_ans = _format_local_lead_answer(question, ctx, sputter_diag, paint_diag, matched_cases)
        answer = f"{llm_text}\n\n{local_ans}" if llm_text else local_ans

    return {
        "answer": answer,
        "mode": mode,
        "specialists": {
            "sputter_washing": sputter_diag,
            "paint_oven": paint_diag,
        },
        "matched_cases": matched_cases,
    }


def ask_qc_agent(
    question: str,
    recent_logs: List[Dict[str, Any]],
    analytics_context: Optional[Dict[str, Any]] = None,
) -> str:
    """Backwards-compatible helper returning only the answer string."""
    return run_multi_agent_analysis(question, recent_logs, analytics_context=analytics_context)["answer"]
