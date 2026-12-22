# FORM PROCESS CONTROL & Physical Line Specifications (Mirror Line)

**Company:** PT. Intan Safety Glass — Mirror Coating Division
**Language Note:** Parameter names match the shop-floor **FORM PROCESS CONTROL** sheet.

---

## 1. Physical Line Constants & Capacities

| Parameter | Value | Operational Meaning |
| --- | --- | --- |
| **1 Pail** | **17 Liter** | Standard transfer pail from mixed drum to `Tong Kecil` |
| **Tong Kecil (Holding/Day Tank)** | **8 Pail (136 Liter)** | Secondary agitated tank feeding `Bak Cat` by gravity |
| **Bak Cat (Coating Pan/Trough)** | **12 Pail (204 Liter)** | Circulating pan feeding `Pisau Cat` curtain coater |
| **Total Circulating Volume** | **~20 Pail (340 Liter)** | Full `Tong Kecil + Bak Cat` capacity; used to estimate `A → B` blend ratio |
| **Transit Time (`Pisau Cat` → Meja QC)** | **3 – 4 menit** (default `3.5 menit`) | Very short lag — QC crater spikes map almost immediately to the active `Bak Cat` state in the same hourly slot |
| **Shift Schedule** | **Shift I & Shift II (8 jam/shift)** | Default Shift I: `08:00–16:00`, Shift II: `16:00–00:00` (editable in Settings) |

---

## 2. Target Specifications from `FORM PROCESS CONTROL` (6 Stations)

### A. STATION WASHING
| Parameter Kontrol | Nilai Target | Frekuensi Cek |
| --- | --- | --- |
| Rasio Komposisi Citrun : Air | `1.2 - 2.4 kg / 120 liter air` | Daily / before production |
| Rasio Komposisi Sabun : Air | `1.3 - 2.5 liter / 255 liter air` | Daily / before production |
| Level Bak Air Bilas | `Terisi Penuh` | Daily / before production |
| Suhu Air Citrun | `75 - 90 °C` | Daily / every 3 hours |
| Kebersihan Filter Blower | `Filter bersih dan tidak tersumbat` | Weekly / after production |
| **TDS Air Demin** | **`< 100 ppm`** | Daily / every 3 hours |
| **pH Air Demin** | **`6 - 8`** | Daily / every 3 hours |
| Kebersihan sikat washing dari partikel | `Sikat washing bersih dari partikel keras` | Weekly |
| **pH Air Sabun** | **`7 - 9`** | Daily / every 3 hours |
| **TDS Air Sabun** | **`150 - 300 ppm`** | Daily / every 3 hours |
| Setting Ketinggian Sikat | `Disesuaikan dengan ketebalan kaca` | Setiap ganti ketebalan kaca |
| Suhu heater oven (washing) | `100 - 350 °C` | Daily / every 3 hours |
| Kebersihan ruangan output washing / input chamber | `Bersih dari debu dan serpihan kaca` | Daily / before production |
| Suhu & Kelembaban Ruang Input Chamber | *(Monitor trend)* | Daily / every 3 hours |
| Bahan Gosok Manual | `Karpet tidak robek, tidak ada serpihan kaca` | Daily / before production |

### B. STATION CHAMBER (Sputtering)
| Parameter Kontrol | Nilai Target | Frekuensi Cek |
| --- | --- | --- |
| Tekanan Chamber 1 | `0 hingga -1 bar` | Daily / every 3 hours |
| Tekanan Chamber 2 | `-1 hingga -2 bar` | Daily / every 3 hours |
| Tekanan Chamber 3 | `-2 hingga -3 bar` | Daily / every 3 hours |
| Tekanan Chamber 4 | `-3 bar` | Daily / every 3 hours |
| Tekanan Chamber 5 | `-2 hingga -3 bar` | Daily / every 3 hours |
| Tekanan Chamber 6 | `-1 hingga -2 bar` | Daily / every 3 hours |
| Tekanan Chamber 7 | `0 hingga -1 bar` | Daily / every 3 hours |
| **Cycle time conveyor** | **`53 - 63 detik`** | Daily / every 3 hours |
| Ampere & Voltase Target 1–6 | `20 - 25 A ; <= 350 V` | Daily / before production |
| Kebersihan Filter VPU | `Filter bersih dan tidak tersumbat` | Weekly / before production |

### C. STATION OUTPUT CHAMBER
| Parameter Kontrol | Nilai Target | Frekuensi Cek |
| --- | --- | --- |
| Kebersihan Ruang Output Chamber | `Bersih dari debu dan serpihan kaca` | Daily / before production |

### D. STATION CAT (Paint Booth)
| Parameter Kontrol | Nilai Target | Frekuensi Cek |
| --- | --- | --- |
| Filter / Saringan Cat | `Bersih / tidak tersumbat` | Before production |
| **Suhu Ruang Produksi** | **`25 - 28 °C`** | Setiap jam |
| **RH Ruang Produksi** | **`40 - 50 %`** | Setiap jam |

> **Humidity & Temp Impact on Coating:** High RH (`> 50%`) introduces moisture into the air/glass/paint surface and increases crater & pinhole risk. High booth temperature (`> 28°C`, especially `38–40°C`) accelerates Xylene evaporation in the `Bak Cat`, causing NK-2 viscosity to climb rapidly.

### E. STATION OVEN
| Parameter Kontrol | Nilai Target | Frekuensi Cek |
| --- | --- | --- |
| Ex Oven 1 – 4 | *(Monitor exhaust status / Hz)* | Daily / every 3 hours |
| Suhu Oven Group 1 & 2 | `210 - 220 °C` | Daily / every 3 hours |
| Suhu Oven Group 3 & 4 | `225 - 230 °C` | Daily / every 3 hours |
| Suhu Oven Group 5 & 6 | `230 - 235 °C` | Daily / every 3 hours |
| Suhu Oven Group 7 & 8 | `230 - 235 °C` | Daily / every 3 hours |
| Suhu Oven Group 9 & 10 | `225 - 220 °C` | Daily / every 3 hours |
| Suhu Oven Group 11 & 12 | `Tidak ada heater` | Daily / every 3 hours |
| Suhu Oven 13 | `Tidak ada heater` | Daily / every 3 hours |

### F. WASHING QC
| Parameter Kontrol | Nilai Target | Frekuensi Cek |
| --- | --- | --- |
| Level bak air bilas | `Penuh` | Daily / before production |
| Kebersihan sikat roll | `Sikat roll bersih, tidak ada partikel keras` | Weekly |
| Kebersihan filter blower | `Filter bersih dan tidak tersumbat` | Weekly / after production |

---

## 3. Critical Discrepancy Note: Oven Profile Conflict

There is a major difference between **two plant documents** for the curing oven:
1. **`FORM PROCESS CONTROL`** lists **`210 – 235 °C`** across Oven Groups 1–10 (very likely **IR heater element/air setpoint** rather than glass surface temperature).
2. **`SOP-PRD-AL956-002`** specifies: **Ch.1–3 Heater OFF (Exhaust ON)**, **Ch.4: 65–70 °C**, **Ch.5–6: 90–105 °C**, **Ch.7–10: 140–145 °C**.
3. **`Fenzi Duralux AL-956 TDS`** specifies curing glass temperature of **`130 – 150 °C`** for `2'30" - 3'30"`.

**Agent Rule:** Always flag **rapid flash-off / solvent-pop crater risk** if early oven zones (`Ch.1–4` or `Group 1&2`) run hotter than intended, and remind engineers to verify whether logged readings are **heater setpoint (°C)** or **actual glass temperature (°C)** using an IR gun / datapaq probe.
