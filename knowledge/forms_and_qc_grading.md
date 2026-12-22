# Shop-Floor Forms, QC Grading & Operational Context (Mirror Line)

**Company:** PT. Intan Safety Glass — Mirror Coating Division
**Process:** Single-coat mirror backing line using Fenzi Duralux AL-956 (`kuning abu-abu` / dark grey, 1K Acrylic) + Xylene thinner.

---

## 1. The 3-Form Process Sequence & How They Connect

All three forms connect through **`Kode Adonan`** (unique paint mix code, e.g. `26221226 A`, `26221226 B`), **hourly timestamps**, and the **conveyor lag time** (minutes required for a mirror to travel from `Pisau Cat` to the QC inspection station).

1. **`FRM-PM-01` — Label Adonan Cat (Batch Card)** *(Mixing Station, 1 sheet per mix)*
   - Tracks raw drum traceability (`No. Batch Cat` / CoA, production date, date opened, 260 kg drum lift mixing, dipstick sludge check `0 mm`), mixing recipe (`130 kg` or `80 kg` paint, actual Xylene added in **Liter**, Xylene type `B` Baru vs `L` Lama and serial no.), homogenization time (`8–10 min`), static de-aeration rest (`15 min` lid loose), `100–150 mesh` nylon bag filtering, post-rest NK-2 viscosity (`Atas` & `Tengah`), and empty drum date/time.
   - Records the **Weekly Target NK-2** and **Booth Temperature (°C)** at the top so every batch trial is traceable.

2. **`FRM-PM-03` — Log Persiapan & Kontrol Line Cat** *(Paint Booth & Line Supply, 1 sheet per shift)*
   - Bridges all mixes (`A`, `B`, `A→B` transition) to the coating head (`Pisau Cat`).
   - Includes the **6-step startup & circulation checklist** from `SOP-PRD-AL956-002` (filter → mix Tong Kecil 8–10 min → rest 10 min → gravity-fill Bak Cat submerged 30–50 mm → rest 5 min → smooth foam-free circulation).
   - Logs **hourly readings (`06:00–16:00`)** aligned with QC Form 3: active `Kode Adonan` / transition (`A`, `B`, `A→B`), `Isi Tong (Pail)`, `Suhu Booth (°C)`, `NK-2 di Tong`, `NK-2 di Bak`, any `Tambah Xylene (Liter + B/L)`, `Cek Pinpoint Pre-Paint (0 / Ada)`, `Oven Ch.4 (°C, max 70°C)`, and curtain/foam condition (`OK / NG`).
   - **Unit standardization rule:** Paint is always weighed in **kg**; Xylene is always measured in **Liter** (never mix kg and L across forms).

3. **`FRM-QCC-04` — Laporan Quality Control Produksi Cermin** *(QC Station, 1 sheet per shift)*
   - Hourly inspection (`08:00–16:00`) grouped by **SKU** (e.g. `C2 4820`, `C2 4836`, `C2 4824`, `C4 7248`), linked to `Kode Adonan` and marked **`Rework? (Y/T)`** so reworked mirrors do not distort first-pass yield.
   - Rule: **Write `0` if empty** (never leave cells blank, so `0` output is distinguishable from a line stop or unrecorded hour).
   - **Mandatory Escalation Trigger:** If `(D + E) > 10 pcs/hour` **OR** `Grade A = 0` for 1 full hour → QC must fill out the bottom `Permasalahan / Pinpoint Pre-Paint / Tindakan / Evaluasi` section and notify the paint operator immediately.

---

## 2. QC Grading Definitions

| Grade | Meaning | Disposition | Notes |
| --- | --- | --- | --- |
| **A** | **0 defects** | Good (Pass) | Target quality grade |
| **B** | Several minor defects **accepted by customer** | Good (Pass) | Acceptable commercial grade |
| **C** | Non-crater defects | Defect / Reject | Must be categorized under pre-printed `Breakdown Defect (C)` |
| **D** | Paint coating **crater defect (< 10 craters)** | **Reworkable** | Track separately from `Rework? = Y` re-inspection |
| **E** | Paint coating **crater defect (> 10 craters)** | **Reworkable** | Severe cratering; investigate immediately |
| **Pecah** | Broken glass | Scrap | Mechanical handling / glass breakage |

### Standard Pre-Printed `Breakdown Defect (C)` Columns
1. `Sompel` (edge chip)
2. `Baret Luar` (outer scratch)
3. `Baret Dalam` (inner scratch)
4. `Bintik` (speck / dot — distinct from paint craters)
5. `Bekas Air` (water stain)
6. `Lain-1`, `Lain-2` (other / shift-specific defects)

---

## 3. Shop-Floor Operational Context & Lessons from 22-12-2026

- **Single-Coat Line:** This mirror line applies a single coat of Fenzi Duralux AL-956 (`kuning abu-abu` / dark grey).
- **Weekly Viscosity Trials:** Operators adjust the target NK-2 viscosity week by week to test which viscosity minimizes defects. **Agent rule:** Whenever telemetry includes `target_nk_sec` and `nk_viscosity_sec`, compare the actual reading against **both** the weekly target (`±1.0 s` tolerance warning) **and** the baseline safe limits in `SOP-PRD-AL956-002` (`25–27 s` at 38–40°C; `28–32 s` at 25–28°C).
- **Xylene Quality (`B` Baru vs `L` Lama):** Operators track whether Xylene is **New (`B`)** or **Reused/Old (`L`)**. Reused Xylene (`L`) can carry trace moisture, oil, or contaminants — a known root cause of surface-tension crater defects (`D`/`E`). Always flag `L` Xylene when craters appear or when top-ups occur.
- **Historical Over-Dilution Observation (22-12-2026):**
  - Operators mixed **130 kg** paint split batches (raw drum Batch `263825`, Fenzi `kuning abu-abu`, prod date `2026-09`) with **34** (Mix A, `26221226 A`) and **36** (Mix B, `26221226 B`) of Xylene — previously ballparking units (`kg` on Form 1 vs `Liter` on Form 2).
  - Running NK-2 viscosities were **`24.0 s`** (rising to `24.9 s` in the `Bak Cat` after 30 min due to evaporation) and **`23.1 s`** (Mix B).
  - Compare to `SOP-PRD-AL956-002` for a **130 kg** split batch: **11.0–12.5 L** at 38–40°C or **14.0–15.0 L** at 25–28°C (explicitly warning *not* to use 28–30 L on a 130 kg split batch).
  - Result on 22-12-2026 (`08:00–12:00`): **0 Grade A mirrors**, only 7 Grade B, and **250+ crater defects (`D` + `E`) between `08:00–10:00`**, before dropping sharply at `10:00–12:00` with no documented action.
- **Mix Transition Blind Spot (`A → B`):** Currently operators do not know the exact minute when Mix A finishes and Mix B hits `Pisau Cat`. Always instruct operators to record `A → B` in `FRM-PM-03` during changeovers and to note tank/pail levels so transition windows can be correlated with QC hours.
- **Crater Triage Rule for the Agent:** Whenever `D` or `E` crater defects spike (`D + E > 10 pcs/hour`):
  1. Check **`pre_paint_pinpoints`** first — if pinpoints appear *before* `Pisau Cat`, the cause is upstream (washer final rinse / air knives / sputtering exit rollers), **not** paint formulation.
  2. Check **`nk_viscosity_sec`** in the `Bak Cat` against both `target_nk_sec` and `SOP-PRD-AL956-002` (watch for over-dilution `< 25 s` at high booth temp).
  3. Check **`xylene_added_l`** relative to `paint_batch_kg` (130 kg max ~15.5 L; 80 kg max ~9.5 L) and **`xylene_type`** (`B` vs `L`).
  4. Check **evaporation / foam / rest time / filter mesh** (`100–150 mesh`, 15 min drum rest, 10 min Tong Kecil rest, 5 min Bak Cat rest) and **`oven_chamber4_temp_c`** (`≤ 70°C`).

---

## 4. Frequent Mirror SKUs (20 Standard Sizes)

Grouped by glass thickness prefix (`C 2` = 2 mm, `C 3` = 3 mm, `C 4` = 4 mm, `C 5` = 5 mm):

- **C 2 (2 mm):** `C 2 48x20`, `C 2 48x24`, `C 2 48x32`, `C 2 48x34`, `C 2 48x36`, `C 2 48x40`, `C 2 52x26`, `C 2 60x48`, `C 2 68x48`, `C 2 72x48`
- **C 3 (3 mm):** `C 3 60x48`, `C 3 72x48`
- **C 4 (4 mm):** `C 4 60x48`, `C 4 72x48`, `C 4 80x40`
- **C 5 (5 mm):** `C 5 60x48`, `C 5 72x48`, `C 5 96x40`, `C 5 96x48`, `C 5 96x72`

> **Process Note:** Whenever switching between glass thickness families (`C 2` ↔ `C 3` ↔ `C 4` ↔ `C 5`), verify **`Setting Ketinggian Sikat`** in **Station Washing** matches the new glass thickness (per `FORM PROCESS CONTROL`).
