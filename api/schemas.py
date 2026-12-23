from datetime import datetime
from typing import Any, Dict, List, Optional

from pydantic import BaseModel, Field


class TelemetryMetrics(BaseModel):
    ambient_temp_c: Optional[float] = Field(None, description="Paint booth or ambient temperature in °C")
    nk_viscosity_sec: Optional[float] = Field(None, description="Ford Cup #4 / NK viscosity in seconds")
    target_nk_sec: Optional[float] = Field(None, description="Weekly trial target NK-2 viscosity in seconds")
    xylene_added_l: Optional[float] = Field(None, description="Liters of Xylene added to batch")
    xylene_type: Optional[str] = Field(None, description="Xylene type: 'B' (Baru/New) or 'L' (Lama/Reused)")
    paint_batch_kg: Optional[float] = Field(None, description="Un-thinned AL-956 weight in kg (e.g. 130 or 80)")
    kode_adonan: Optional[str] = Field(None, description="Unique paint mix code from FRM-PM-01/FRM-PM-03 (e.g. 26221226 A)")
    pre_paint_pinpoints: Optional[int] = Field(None, description="Pinpoints counted before Pisau Cat")
    post_paint_pinpoints: Optional[int] = Field(None, description="Pinpoints counted after curing")
    ro_conductivity_us_cm: Optional[float] = Field(None, description="Washer final rinse conductivity (Phase 3 IoT)")
    oven_chamber4_temp_c: Optional[float] = Field(None, description="Oven Chamber 4 temperature in °C")
    sku: Optional[str] = Field(None, description="Mirror SKU inspected on FRM-QCC-04 (e.g. C2 4820)")
    is_rework: Optional[bool] = Field(None, description="True if inspecting reworked mirrors rather than first-pass output")
    qty_a: Optional[int] = Field(None, description="Grade A qty (0 defects - Good)")
    qty_b: Optional[int] = Field(None, description="Grade B qty (minor acceptable defects - Good)")
    qty_c: Optional[int] = Field(None, description="Grade C qty (non-crater defects)")
    qty_d: Optional[int] = Field(None, description="Grade D qty (paint crater < 10 - Rework)")
    qty_e: Optional[int] = Field(None, description="Grade E qty (paint crater > 10 - Rework)")
    qty_pecah: Optional[int] = Field(None, description="Broken glass qty")
    defect_c_breakdown: Optional[dict[str, int]] = Field(
        None,
        description="Breakdown of Grade C defects (Sompel, Baret Luar, Baret Dalam, Bintik, Bekas Air, Lain-1, Lain-2)",
    )


class TelemetryPayload(BaseModel):
    timestamp: str = Field(default_factory=lambda: datetime.utcnow().isoformat() + "Z")
    line: str = Field(default="mirror_line_1")
    station: str = Field(..., description="e.g. paint_booth, washer_ro_rinse, sputter_exit, oven_chamber_4")
    batch_id: Optional[str] = Field(None, description="CoA batch ID, e.g. 264017 or 263824")
    source: str = Field(default="manual_log", description="manual_log or esp32_sensor")
    metrics: TelemetryMetrics
    notes: Optional[str] = None


class AskRequest(BaseModel):
    question: str = Field(..., description="Operator or engineer troubleshooting question")
    prod_date: Optional[str] = Field(None, description="Optional YYYY-MM-DD scope for analysis")
    shift: Optional[str] = Field(None, description="Optional shift scope ('I' or 'II')")


class SettingsUpdate(BaseModel):
    weekly_target_nk_sec: Optional[float] = None
    weekly_target_nk_tol: Optional[float] = None
    conveyor_lag_min: Optional[float] = None
    pail_liters: Optional[float] = None
    tong_kecil_pails: Optional[float] = None
    bak_cat_pails: Optional[float] = None
    shift1_hours: Optional[str] = None
    shift2_hours: Optional[str] = None
    active_kode_adonan: Optional[str] = None
    sku_presets: Optional[List[str]] = None


class PaintBatchCreate(BaseModel):
    prod_date: str
    shift: str = "I"
    kode_adonan: str
    drum_batch_no: Optional[str] = None
    drum_prod_date: Optional[str] = None
    paint_color: Optional[str] = "Fenzi AL-956 (Kuning Abu-abu)"
    paint_batch_kg: Optional[float] = 130.0
    xylene_added_l: Optional[float] = None
    xylene_type: Optional[str] = "B"
    xylene_serial: Optional[str] = None
    booth_temp_c: Optional[float] = None
    target_nk_sec: Optional[float] = None
    nk_raw_top: Optional[float] = None
    nk_raw_mid: Optional[float] = None
    nk_mix_top: Optional[float] = None
    nk_mix_mid: Optional[float] = None
    dipstick_sludge_ok: Optional[bool] = True
    rest_minutes: Optional[float] = None
    filtered_100_150_mesh: Optional[bool] = True
    notes: Optional[str] = None


class LineCheckCreate(BaseModel):
    prod_date: str
    shift: str = "I"
    hour_slot: str
    kode_adonan: Optional[str] = None
    is_transition: bool = False
    pails_loaded_tong: Optional[float] = None
    booth_temp_c: Optional[float] = None
    booth_rh_pct: Optional[float] = None
    nk_tong_sec: Optional[float] = None
    nk_bak_sec: Optional[float] = None
    target_nk_sec: Optional[float] = None
    xylene_topup_l: Optional[float] = 0.0
    xylene_type: Optional[str] = "B"
    pre_paint_pinpoints: Optional[int] = 0
    oven_ch4_temp_c: Optional[float] = None
    curtain_status: Optional[str] = "OK"
    startup_checklist: Optional[Dict[str, bool]] = None
    notes: Optional[str] = None


class QcLogCreate(BaseModel):
    prod_date: str
    shift: str = "I"
    hour_slot: str
    sku: Optional[str] = None
    kode_adonan: Optional[str] = None
    is_rework: bool = False
    qty_a: int = 0
    qty_b: int = 0
    qty_c: int = 0
    qty_d: int = 0
    qty_e: int = 0
    qty_pecah: int = 0
    defect_c_breakdown: Optional[Dict[str, int]] = None
    pre_paint_pinpoint_check: Optional[str] = "Tidak"
    problem_note: Optional[str] = None
    action_note: Optional[str] = None
    evaluation_note: Optional[str] = None


class ProcessControlCreate(BaseModel):
    prod_date: str
    shift: str = "I"
    hour_slot: str
    station: str
    metrics: Dict[str, Any] = Field(default_factory=dict)
    issue_note: Optional[str] = None
    action_note: Optional[str] = None


class SolvedCaseCreate(BaseModel):
    prod_date: str
    shift: Optional[str] = "I"
    symptom_category: str
    sku: Optional[str] = None
    kode_adonan: Optional[str] = None
    root_cause: str
    action_taken: str
    result_evaluation: Optional[str] = None
    crater_before_pct: Optional[float] = None
    crater_after_pct: Optional[float] = None


class CoaCreate(BaseModel):
    material_type: str = Field(..., description="'PAINT' or 'XYLENE'")
    batch_no: str
    supplier: Optional[str] = None
    product_name: Optional[str] = None
    prod_date: Optional[str] = None
    inspection_date: Optional[str] = None
    fc4_viscosity_sec: Optional[float] = None
    solids_pct: Optional[float] = None
    density_kg_l: Optional[float] = None
    purity_pct: Optional[float] = None
    moisture_pct: Optional[float] = None
    qc_result: Optional[str] = "PASS"
    source: Optional[str] = "manual"
    notes: Optional[str] = None
