# Expert Playbook: Glass Washing & Aluminum Magnetron Sputtering

**Company:** PT. Intan Safety Glass — Mirror Coating Division
**Process:** Clear float glass (`2 mm`, `3 mm`, `4 mm`, `5 mm`) → **Station Washing** → **7-Chamber Vacuum Aluminum (`Al`) Sputtering** (`6 Al Targets`) → **Output Chamber** → Single-coat Fenzi AL-956 curtain coating.

---

## 1. Station Washing — Glass Surface Prep Science

Good **Aluminum (`Al`)** adhesion and pinhole-free mirrors depend on a chemically clean, mineral-free, completely dry glass surface *before* entering Chamber 1.

| Parameter | Target (`FORM PROCESS CONTROL`) | Physics & Failure Mechanism When Out of Spec |
| --- | --- | --- |
| **Citrun : Air** | `1.2 – 2.4 kg / 120 L` (`75–90°C`) | Mild acid bath removes alkaline storage haze, oil film, and silicate staining. Low temp or weak ratio leaves hydrophobic patches → poor Al wetting & hazy/peeling spots. |
| **Sabun : Air** | `1.3 – 2.5 L / 255 L` (`pH 7–9`, `TDS 150–300 ppm`) | Emulsifies fingerprints, glass-cutting oil, and dust. Over-dosed soap leaves surfactant residue that outgasses inside vacuum or repels Fenzi AL-956 paint. |
| **Demin Final Rinse (`TDS`)** | **`< 100 ppm`** (`pH 6–8`) | **#1 upstream cause of bright pre-paint pinpoints and `Bekas Air`.** High TDS leaves invisible dried salt/mineral specks that either block Al deposition or cause localized moisture/osmo-blisters & crater nucleation under paint. |
| **Setting Ketinggian Sikat** | Match thickness (`C 2`=2mm, `C 3`=3mm, `C 4`=4mm, `C 5`=5mm) | **Too tight:** glass scratches (`Baret Dalam` / `Baret Luar`), motor drag, particle shedding. **Too loose:** uncleaned surface haze, `Bintik`, & poor Al bonding. |
| **Suhu Heater Oven Washing** | `100 – 350°C` | Evaporates final rinse water completely before Chamber 1. Too cool = trapped moisture entering vacuum (oxidized Al, pressure spikes). Too hot = thermal shock or overly warm glass entering coating zone if dwell is short. |
| **Filter Blower & Karpet Gosok Manual** | Clean / intact, zero glass shards | Torn carpet or shard-loaded brushes create repeating linear scratches (`Baret`) and micro-chips (`Sompel`). Clogged blower filters blow dust onto dried glass. |

---

## 2. 7-Chamber Aluminum (`Al`) Magnetron Sputtering

### Vacuum Gradient (`Ch.1` → `Ch.7`)
- **Ch.1 & Ch.7:** `0 hingga -1 bar` (load-lock entry/exit transitions)
- **Ch.2 & Ch.6:** `-1 hingga -2 bar` (buffer transition stages)
- **Ch.3 & Ch.5:** `-2 hingga -3 bar` (intermediate isolation)
- **Ch.4:** **`-3 bar`** (deepest main deposition vacuum zone)

### Key Sputtering Defect Mechanisms (Aluminum Line)
1. **Vacuum Drop / Micro-Leak (Pressure rises closer to `0 bar`):**
   - Residual oxygen/water vapor reacts with sputtered **Aluminum**, turning the reflective layer **hazy, dull, or yellowish** (`Al₂O₃` partial oxidation) and degrading mirror brightness and paint adhesion.
2. **Al Target Arcing / Poisoning (`Targets 1–6`, Target: `20–25 A ; ≤ 350 V`):**
   - Voltage spiking `> 350 V` or unstable current indicates target surface oxidation, flaking shield build-up, or contamination. Arcing ejects molten/solid Al micro-droplets ("spatter") onto glass → **sharp pre-paint pinpoints or tiny bright `Bintik` defects**.
3. **Cycle Time Conveyor (`53 – 63 detik`):**
   - **Too fast (`< 53 s`):** Al coating film becomes too thin → translucent light-void pinpoints visible over backlight *before* painting, and poor opacity.
   - **Too slow (`> 63 s`):** Excess thermal/plasma heat builds up in the glass exiting `Ch.7` → warm glass reaching `Pisau Cat` flashes Xylene off prematurely, aggravating **solvent-pop craters** and viscosity creep.
4. **Filter VPU & Ruang Output Chamber:**
   - Loose Al dust flakes or broken glass shards inside the Output Chamber fall onto freshly sputtered Al *right before* `Pisau Cat`, appearing as trapped specks (`Bintik`) or localized fisheyes/craters.

---

## 3. Upstream vs. Paint Triage Matrix

Use this quick decision table whenever **`D`/`E` craters or pinpoints** jump:

| Clue Observed | Most Likely Root Cause | Immediate Action |
| --- | --- | --- |
| **`pre_paint_pinpoints > 0`** (bright light-void dots visible *before* `Pisau Cat`) | **UPSTREAM** (Washing / Demin / Sputtering) | **DO NOT** adjust paint recipe! Check Demin TDS (`<100 ppm`), air knives, brush height, Al target arcing (`V > 350 V`), and Output Chamber cleanliness. |
| **`TDS Air Demin ≥ 100 ppm`** + `Bekas Air` | **WASHING** final rinse contamination | Replace/regenerate Demin resin or RO cartridge; flush final rinse tank & check nozzles. |
| **Linear scratches (`Baret Luar`/`Baret Dalam`) on one thickness family (`C 2` vs `C 5`)** | **WASHING BRUSH HEIGHT** or **ROLLERS** | Recheck `Setting Ketinggian Sikat` after thickness changeover; inspect manual carpet & Washing QC roll brushes. |
| **`pre_paint_pinpoints == 0`**, craters appear *only after* `Pisau Cat` & Oven | **PAINT / CURTAIN COATER / OVEN** | Hand off to **Curtain Coating & Oven Playbook**: check Xylene dosing (`B` vs `L`), NK-2 viscosity, rest time, Booth Temp/RH, and Oven Ch.1–4 flash-off. |
