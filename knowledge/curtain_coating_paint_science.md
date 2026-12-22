# Expert Playbook: Fenzi AL-956 Curtain Coating & Oven Curing Science

**Company:** PT. Intan Safety Glass — Mirror Coating Division
**System:** Single-coat **Fenzi Duralux AL-956** (1K Acrylic, Dark Grey / `Kuning Abu-abu`, Solids `62–67%`, Density `1.37–1.42 kg/L`, target dry film `30–45 µm`) thinned with **Pure Xylene (99.91%)**.

Because this is a **single-coat** mirror line, there is **zero second base coat** to hide craters, pinholes, or film thinness. Every mixing, booth, and oven variable matters immediately.

---

## 1. The 4 Crater / Pinhole Mechanisms (How to Tell Them Apart)

Never treat all craters the same. Classify the mechanism first:

### Type 1: Surface-Tension Crater (Fisheye / *Kawah Minyak-Silikon*)
- **Visual sign:** Round crater with a raised ring/rim and a tiny contaminant dot or shiny Al exposed at the center.
- **Root causes on this line:**
  - **Reused / Old Xylene (`L`)** carrying trace moisture, compressor oil, or grease.
  - **High Booth Humidity (`RH > 50%`)** condensing microscopic water droplets onto cold/freshly-coated film.
  - Silicone/oil mist from nearby equipment, dirty gloves, or contaminated exit rollers.
- **Fix:** Switch immediately to **Fresh Xylene (`B`)**, verify Booth `RH 40–50%`, inspect rollers/air lines, and wipe contamination source.

### Type 2: Solvent-Pop Crater (*Kawah Didih Pelarut*)
- **Visual sign:** Dense clusters of small-to-large popped craters/blisters — often **Grade D (<10)** and **Grade E (>10)** spiking across multiple SKUs right after curing.
- **Root causes on this line:**
  - **Severe Over-Dilution (Excess Xylene):** e.g., **22-12-2026 baseline** added `34–36 L` Xylene to `130 kg` paint (`NK 23.1–24.0 s`) vs. `SOP-PRD-AL956-002` limit of `11.0–12.5 L` (`38–40°C`) or `14.0–15.0 L` (`25–28°C`). Excess Xylene traps solvent deep in the wet film that boils out violently in the oven.
  - **Early Oven Zones Too Hot:** Glass surface heating above `70°C` in Ch.1–4 before solvent finishes flashing off skins over the top, forcing vapor to burst through as craters.
  - **Warm Glass from Sputtering:** Slow conveyor cycle time (`>63 s`) leaving hot glass entering `Pisau Cat`.
- **Fix:** Stop overdosing Xylene (blend in un-thinned AL-956 to restore `NK ≥ 25–28 s`), verify **Oven Ch.1–3 Exhaust ON / Heater OFF** and glass surface `≤ 70°C` at Ch.4.

### Type 3: Air-Bubble Pinhole (*Gelembung Mikro*)
- **Visual sign:** Smooth tiny round pinholes without a shiny oil core, often evenly scattered right after loading a fresh mix.
- **Root causes on this line:**
  - Skipping static **de-aeration rest** (`15 min` drum loose lid, `10 min` Tong Kecil motor OFF, `5 min` Bak Cat).
  - High-speed vortex mixing or **mixing inside `Bak Cat`** while running.
  - Gravity-filling `Bak Cat` without a **submerged pipe (`30–50 mm`)** so paint splashes air into the pan.
  - Skipping or clogging the **`100–150 mesh` nylon filter bag**.
- **Fix:** Enforce all 3 rest timers, keep fill pipe submerged, stop any agitation inside `Bak Cat`, check curtain for visible foam/bubbles (`Tirai/Busa = NG`).

### Type 4: Curtain Break / Thin-Film Void
- **Visual sign:** Streaking, bare Al edges, or thin orange-peel voids when wet film collapses.
- **Root causes:** Viscosity drops too low (`<25 s` at `>38°C`), solids content diluted far below target by double-dosing Xylene, or debris stuck in the `Pisau Cat` slot.
- **Fix:** Clean `Pisau Cat` lip, restore viscosity into SOP window, and verify fresh filter.

---

## 2. Viscosity (`NK-2`), Booth Temp & Evaporation Dynamics

- **Temperature lowers measured viscosity** even with identical Xylene:
  - At **`38–40°C`**: `130 kg` needs **`11.0–12.5 L`** Xylene → target **`25–27 s`**.
  - At **`25–28°C`**: `130 kg` needs **`14.0–15.0 L`** Xylene → target **`28–32 s`**.
- **Open-pan evaporation drift:** On 22-12-2026, Mix A rose from **`24.00 s` → `24.90 s` in just 30 minutes** inside the `Bak Cat`. That is **+0.9 s / 30 min** (faster if booth temp >28°C). Operators must log **`NK-2 di Bak` every hour**, never only at mixing.
- **Weekly Trial Discipline:** Change **one target variable at a time** (typically `±0.5–1.0 s` NK-2), hold **Fresh Xylene (`B`)**, keep rest times compliant, and judge results across full **first-pass** output (never mixed with `Rework`).

---

## 3. Confirmed Oven Model: Heater Display vs. Glass Surface Temperature

PT. Intan Safety Glass confirmed **both** sets of numbers are valid and measure **different things**:
- **`FORM PROCESS CONTROL` (`210–235°C` across Groups 1–10):** **IR Heater Display Setpoint** (radiant emitter temperature).
  - Group 1 & 2: `210–220 °C` | Group 3 & 4: `225–230 °C` | Group 5 & 6: `230–235 °C` | Group 7 & 8: `230–235 °C` | Group 9 & 10: `220–225 °C` | Group 11–13: No heater (cooling).
- **`SOP-PRD-AL956-002` (`Ch.1–3 OFF`, `Ch.4: 65–70°C`, `Ch.5–6: 90–105°C`, `Ch.7–10: 140–145°C`) & Fenzi TDS (`130–150°C` for `2'30"–3'30"`):** **Actual Glass Surface Temperature**.

> **Engineering Rule:** Never confuse heater display (`210–235°C`) with glass surface temperature (`65–145°C`). If **Solvent-Pop** craters appear even when heater displays look "in spec", check actual **glass surface temperature** with an IR gun at the end of flash-off (`Ch.4`) and verify **`Ex Oven 1–4` exhaust fans** are clearing Xylene vapor rapidly.

---

## 4. Mix Changeover (`A → B`) Mass-Balance Math

Using PT. Intan Safety Glass's confirmed tank capacities:
- **`1 Pail = 17 Liter`**
- **`Tong Kecil = 8 Pail (136 Liter)`**
- **`Bak Cat = 12 Pail (204 Liter)`**
- **Total Circulating System = `20 Pail (340 Liter)`**
- **Conveyor Lag (`Pisau Cat → Meja QC`) = `3–4 menit`** (QC reflects the `Bak Cat` mix almost immediately in the *same* hourly slot!)

When loading `N` pails of Mix `B` into a circulating system containing Mix `A`:
- Estimated immediate new-mix share ≈ `(N × 17 L) / 340 L` (e.g., `4 pails = 68 L ≈ 20%`, `8 pails = 136 L ≈ 40%`).
- Complete flush/turnover requires roughly **2 to 3 full reloads** — always tag those transition hours as **`A→B`** on `FRM-PM-03` so mixed-batch behavior does not distort weekly NK trial averages.
