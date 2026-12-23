const HOUR_SLOTS = [
  "06:00-07:00", "07:00-08:00", "08:00-09:00", "09:00-10:00",
  "10:00-11:00", "11:00-12:00", "12:00-13:00", "13:00-14:00",
  "14:00-15:00", "15:00-16:00", "16:00-17:00", "17:00-18:00",
  "18:00-19:00", "19:00-20:00", "20:00-21:00", "21:00-22:00",
  "22:00-23:00", "23:00-00:00"
];

const QC_GRADES = [
  { key: "qty_a", label: "A — BAGUS SEMPURNA", sub: "0 cacat", cls: "good" },
  { key: "qty_b", label: "B — BAGUS DITERIMA", sub: "Cacat kecil OK", cls: "good" },
  { key: "qty_c", label: "C — CACAT LAIN", sub: "Isi rincian C", cls: "" },
  { key: "qty_d", label: "D — KAWAH (< 10)", sub: "Bisa Rework", cls: "crater" },
  { key: "qty_e", label: "E — KAWAH (> 10)", sub: "Rework Berat", cls: "crater" },
  { key: "qty_pecah", label: "PECAH", sub: "Kaca pecah", cls: "" },
];

const STATION_FIELDS = {
  WASHING: [
    { key: "suhu_air_citrun", label: "Suhu Air Citrun (°C)", hint: "75–90 °C", type: "number", min: 75, max: 90 },
    { key: "tds_air_demin", label: "TDS Air Demin (ppm)", hint: "< 100 ppm", type: "number", max: 99.99 },
    { key: "ph_air_demin", label: "pH Air Demin", hint: "6–8", type: "number", min: 6, max: 8 },
    { key: "ph_air_sabun", label: "pH Air Sabun", hint: "7–9", type: "number", min: 7, max: 9 },
    { key: "tds_air_sabun", label: "TDS Air Sabun (ppm)", hint: "150–300 ppm", type: "number", min: 150, max: 300 },
    { key: "suhu_heater_washing", label: "Suhu Heater Washing (°C)", hint: "100–350 °C", type: "number", min: 100, max: 350 },
    { key: "level_bak_bilas", label: "Air Bak Bilas", hint: "Harus Penuh", type: "select", opts: ["Penuh", "Kurang"] },
    { key: "kebersihan_ruang_output", label: "Kebersihan Output Washing", hint: "Bersih", type: "select", opts: ["OK", "Kotor"] },
    { key: "bahan_gosok_manual", label: "Karpet Gosok Manual", hint: "Tidak robek", type: "select", opts: ["OK", "Robek"] },
    { key: "rasio_citrun_air", label: "Rasio Citrun : Air", hint: "1.2–2.4 kg / 120 L", type: "text" },
    { key: "rasio_sabun_air", label: "Rasio Sabun : Air", hint: "1.3–2.5 L / 255 L", type: "text" },
  ],
  CHAMBER: [
    { key: "cycle_time_sec", label: "Cycle Time Conveyor (dtk)", hint: "53–63 dtk", type: "number", min: 53, max: 63 },
    { key: "tekanan_ch1", label: "Tekanan Chamber 1 (bar)", hint: "0 s/d -1", type: "number", min: -1, max: 0 },
    { key: "tekanan_ch2", label: "Tekanan Chamber 2 (bar)", hint: "-1 s/d -2", type: "number", min: -2, max: -1 },
    { key: "tekanan_ch3", label: "Tekanan Chamber 3 (bar)", hint: "-2 s/d -3", type: "number", min: -3, max: -2 },
    { key: "tekanan_ch4", label: "Tekanan Chamber 4 (bar)", hint: "-3 bar", type: "number", min: -3.2, max: -2.8 },
    { key: "tekanan_ch5", label: "Tekanan Chamber 5 (bar)", hint: "-2 s/d -3", type: "number", min: -3, max: -2 },
    { key: "tekanan_ch6", label: "Tekanan Chamber 6 (bar)", hint: "-1 s/d -2", type: "number", min: -2, max: -1 },
    { key: "tekanan_ch7", label: "Tekanan Chamber 7 (bar)", hint: "0 s/d -1", type: "number", min: -1, max: 0 },
    { key: "ampere_t1", label: "Ampere Target 1 (A)", hint: "20–25 A", type: "number", min: 20, max: 25 },
    { key: "volt_t1", label: "Voltase Target 1 (V)", hint: "≤ 350 V", type: "number", max: 350 },
    { key: "filter_vpu", label: "Filter VPU", hint: "Bersih", type: "select", opts: ["OK", "Tersumbat"] },
  ],
  OUTPUT_CHAMBER: [
    { key: "kebersihan_output_chamber", label: "Kebersihan Output Chamber", hint: "Bebas debu & kaca", type: "select", opts: ["OK", "Kotor"] },
  ],
  CAT: [
    { key: "filter_saringan_cat", label: "Saringan Cat", hint: "Bersih", type: "select", opts: ["OK", "Tersumbat"] },
    { key: "suhu_ruang_cat", label: "Suhu Ruang Cat (°C)", hint: "25–28 °C", type: "number", min: 25, max: 28 },
    { key: "rh_ruang_cat", label: "Kelembapan / RH (%)", hint: "40–50 %", type: "number", min: 40, max: 50 },
  ],
  OVEN: [
    { key: "oven_g1_2", label: "Oven Group 1 & 2 (°C)", hint: "Display 210–220 °C", type: "number", min: 210, max: 220 },
    { key: "oven_g3_4", label: "Oven Group 3 & 4 (°C)", hint: "Display 225–230 °C", type: "number", min: 225, max: 230 },
    { key: "oven_g5_6", label: "Oven Group 5 & 6 (°C)", hint: "Display 230–235 °C", type: "number", min: 230, max: 235 },
    { key: "oven_g7_8", label: "Oven Group 7 & 8 (°C)", hint: "Display 230–235 °C", type: "number", min: 230, max: 235 },
    { key: "oven_g9_10", label: "Oven Group 9 & 10 (°C)", hint: "Display 220–225 °C", type: "number", min: 220, max: 225 },
    { key: "ex_oven_1", label: "Ex Oven 1", hint: "Status / Hz", type: "text" },
    { key: "ex_oven_2", label: "Ex Oven 2", hint: "Status / Hz", type: "text" },
    { key: "ex_oven_3", label: "Ex Oven 3", hint: "Status / Hz", type: "text" },
    { key: "ex_oven_4", label: "Ex Oven 4", hint: "Status / Hz", type: "text" },
  ],
  WASHING_QC: [
    { key: "level_bak_bilas_qc", label: "Air Bak Bilas QC", hint: "Penuh", type: "select", opts: ["Penuh", "Kurang"] },
    { key: "kebersihan_sikat_roll", label: "Sikat Roll QC", hint: "Bersih", type: "select", opts: ["OK", "Kotor"] },
    { key: "kebersihan_filter_blower_qc", label: "Filter Blower QC", hint: "Bersih", type: "select", opts: ["OK", "Tersumbat"] },
  ],
};

let state = {
  settings: null,
  shift: "I",
  currentStation: "WASHING",
  activeTab: "adonan",
  mode: "operator",
  supTab: "analisis",
  skuFilter: "ALL",
  coas: [],
};

function todayIso() {
  const d = new Date();
  const off = d.getTimezoneOffset();
  return new Date(d.getTime() - off * 60000).toISOString().slice(0, 10);
}

function getCtxDate() {
  return document.getElementById("ctx-date").value || todayIso();
}

function currentHourSlot() {
  const h = new Date().getHours();
  if (h < 6) return "06:00-07:00";
  const next = (h + 1) % 24;
  return `${String(h).padStart(2, "0")}:00-${String(next).padStart(2, "0")}:00`;
}

function toast(msg, isError = false) {
  const el = document.getElementById("toast");
  el.textContent = msg;
  el.className = `toast${isError ? " error" : ""}`;
  setTimeout(() => el.classList.add("hidden"), 3500);
}

function showOpFeedback(type, title, details = []) {
  const el = document.getElementById("op-feedback");
  if (!el) return;
  const cls = type === "alert" ? "feedback-alert" : type === "warn" ? "feedback-warn" : "feedback-ok";
  const detailHtml = details.length ? `<div style="margin-top:6px;font-weight:700;">${details.map(escapeHtml).join("<br/>")}</div>` : "";
  el.className = `feedback-banner ${cls}`;
  el.innerHTML = `${escapeHtml(title)}${detailHtml}`;
  el.scrollIntoView({ behavior: "smooth", block: "nearest" });
}

function clearOpFeedback() {
  const el = document.getElementById("op-feedback");
  if (el) el.classList.add("hidden");
}

async function api(path, options = {}) {
  const res = await fetch(path, {
    headers: { "Content-Type": "application/json" },
    ...options,
  });
  if (!res.ok) {
    const txt = await res.text();
    throw new Error(txt || `HTTP ${res.status}`);
  }
  return res.json();
}

function escapeHtml(s) {
  return String(s ?? "")
    .replace(/&/g, "&amp;")
    .replace(/</g, "&lt;")
    .replace(/>/g, "&gt;")
    .replace(/"/g, "&quot;");
}

function populateHourSelects() {
  const cur = currentHourSlot();
  document.querySelectorAll(".hour-select").forEach((sel) => {
    sel.innerHTML = HOUR_SLOTS.map(
      (slot) => `<option value="${slot}" ${slot === cur ? "selected" : ""}>${slot}</option>`
    ).join("");
  });
}

function buildQcCounters() {
  const grid = document.getElementById("qc-counters");
  grid.innerHTML = QC_GRADES.map(
    (g) => `
    <div class="counter-row ${g.cls}">
      <div class="counter-head">
        <span class="counter-label">${g.label}</span>
        <span class="counter-sub">${g.sub}</span>
      </div>
      <div class="counter-controls">
        <button type="button" class="cnt-btn" data-key="${g.key}" data-delta="-1">-1</button>
        <input type="number" inputmode="numeric" min="0" value="0" id="${g.key}" class="cnt-input" />
        <button type="button" class="cnt-btn plus" data-key="${g.key}" data-delta="1">+1</button>
        <button type="button" class="cnt-btn plus" data-key="${g.key}" data-delta="5">+5</button>
      </div>
    </div>`
  ).join("");

  grid.querySelectorAll(".cnt-btn").forEach((btn) => {
    btn.addEventListener("click", () => {
      const inp = document.getElementById(btn.dataset.key);
      inp.value = Math.max(0, (parseInt(inp.value, 10) || 0) + parseInt(btn.dataset.delta, 10));
      updateQcLiveState();
    });
  });

  grid.querySelectorAll(".cnt-input").forEach((inp) => inp.addEventListener("input", updateQcLiveState));
}

function updateQcLiveState() {
  const val = (id) => Math.max(0, parseInt(document.getElementById(id).value, 10) || 0);
  const a = val("qty_a"), b = val("qty_b"), c = val("qty_c"), d = val("qty_d"), e = val("qty_e"), p = val("qty_pecah");
  const total = a + b + c + d + e + p;
  document.getElementById("qc-total-display").textContent = `${total} pcs`;

  if (c > 0) document.getElementById("details-defect-c").open = true;

  const alertBox = document.getElementById("qc-live-alert");
  const isRework = document.getElementById("q-rework").value === "1";
  const msgs = [];
  if (d + e > 10) {
    msgs.push(`⚠️ PERHATIAN KAWAH TINGGI: D + E = ${d + e} pcs! Wajib isi Masalah di Langkah 3 & lapor Operator Cat.`);
  }
  if (a === 0 && total > 0 && !isRework) {
    msgs.push("⚠️ Grade A = 0 pcs. Mohon tulis alasannya di Langkah 3.");
  }
  if (msgs.length) {
    alertBox.innerHTML = msgs.join("<br/>");
    alertBox.classList.remove("hidden");
  } else {
    alertBox.classList.add("hidden");
  }
}

function renderSettingsUI() {
  const s = state.settings;
  if (!s) return;
  document.getElementById("pill-target-nk").textContent = `Target NK: ${s.weekly_target_nk_sec} ±${s.weekly_target_nk_tol} dtk`;
  document.getElementById("pill-active-batch").textContent = `Adonan: ${s.active_kode_adonan || "Belum ada"}`;
  document.getElementById("line-cap-hint").textContent = `1 pail = ${s.pail_liters} L`;
  document.getElementById("qc-lag-hint").textContent = `Jeda Cat → QC: ${s.conveyor_lag_min} mnt`;

  if (s.active_kode_adonan) {
    if (!document.getElementById("l-kode").value) document.getElementById("l-kode").value = s.active_kode_adonan;
    if (!document.getElementById("q-kode").value) document.getElementById("q-kode").value = s.active_kode_adonan;
  }

  renderSkuChips();

  document.getElementById("s-nk").value = s.weekly_target_nk_sec;
  document.getElementById("s-tol").value = s.weekly_target_nk_tol;
  document.getElementById("s-lag").value = s.conveyor_lag_min;
  document.getElementById("s-pail").value = s.pail_liters;
  document.getElementById("s-tong").value = s.tong_kecil_pails;
  document.getElementById("s-bak").value = s.bak_cat_pails;
  document.getElementById("s-skus").value = (s.sku_presets || []).join(", ");
}

function renderSkuChips() {
  const s = state.settings;
  if (!s) return;
  const skuWrap = document.getElementById("sku-chips");
  const filter = state.skuFilter || "ALL";
  const currentSku = document.getElementById("q-sku").value.trim();
  const filtered = (s.sku_presets || []).filter(
    (sku) => filter === "ALL" || sku.startsWith(`${filter} `) || sku === filter
  );
  skuWrap.innerHTML = filtered
    .map(
      (sku) =>
        `<button type="button" class="chip-btn ${sku === currentSku ? "active" : ""}" data-sku="${escapeHtml(sku)}">${escapeHtml(sku)}</button>`
    )
    .join("");
  skuWrap.querySelectorAll(".chip-btn").forEach((btn) => {
    btn.addEventListener("click", () => {
      skuWrap.querySelectorAll(".chip-btn").forEach((x) => x.classList.remove("active"));
      btn.classList.add("active");
      document.getElementById("q-sku").value = btn.dataset.sku;
    });
  });
}

function updateBatchLiveWarning() {
  const kg = parseFloat(document.getElementById("b-kg").value);
  const xl = parseFloat(document.getElementById("b-xylene").value);
  const xtype = document.getElementById("b-xtype").value;
  const box = document.getElementById("batch-live-warning");
  const msgs = [];
  let severe = false;

  if (!isNaN(kg) && !isNaN(xl)) {
    if (kg >= 120 && kg <= 140 && xl > 15.5) {
      severe = true;
      msgs.push(`🚫 XYLENE TERLALU BANYAK! ${xl} L untuk ${kg} kg melewati batas SOP (maks. 15.5 L).`);
    } else if (kg >= 75 && kg <= 85 && xl > 9.5) {
      severe = true;
      msgs.push(`🚫 XYLENE TERLALU BANYAK! ${xl} L untuk ${kg} kg melewati batas SOP (maks. 9.5 L).`);
    }
  }
  if (xtype === "L") {
    msgs.push("⚠️ Hati-hati: Xylene LAMA (L) bisa membawa air atau oli pemicu kawah.");
  }

  if (msgs.length) {
    box.innerHTML = msgs.join("<br/>");
    box.className = `alert-box${severe ? "" : " warn"}`;
  } else {
    box.classList.add("hidden");
  }
}

function suggestKodeAdonan() {
  const parts = getCtxDate().split("-");
  if (parts.length !== 3) return;
  document.getElementById("b-kode").value = `26${parts[2]}${parts[1]}${parts[0].slice(-2)} A`;
}

function renderStationFields(station) {
  state.currentStation = station;
  const wrap = document.getElementById("pc-dynamic-fields");
  const fields = STATION_FIELDS[station] || [];
  wrap.innerHTML = fields
    .map((f) => {
      if (f.type === "select") {
        const opts = f.opts.map((o) => `<option value="${o}">${o}</option>`).join("");
        return `<div class="field"><label>${f.label} <span class="spec-hint">${f.hint}</span></label>
          <select data-pckey="${f.key}">${opts}</select></div>`;
      }
      const minAttr = f.min !== undefined ? `data-min="${f.min}"` : "";
      const maxAttr = f.max !== undefined ? `data-max="${f.max}"` : "";
      const stepAttr = f.type === "number" ? 'step="0.01" inputmode="decimal"' : "";
      return `<div class="field"><label>${f.label} <span class="spec-hint">${f.hint}</span></label>
        <input type="${f.type}" ${stepAttr} data-pckey="${f.key}" ${minAttr} ${maxAttr} placeholder="Target: ${f.hint}" /></div>`;
    })
    .join("");

  wrap.querySelectorAll('input[type="number"]').forEach((inp) => {
    inp.addEventListener("input", () => {
      if (inp.value === "") {
        inp.classList.remove("input-ok", "input-oos");
        return;
      }
      const v = parseFloat(inp.value);
      const min = inp.dataset.min !== undefined ? parseFloat(inp.dataset.min) : null;
      const max = inp.dataset.max !== undefined ? parseFloat(inp.dataset.max) : null;
      const bad = (min !== null && v < min) || (max !== null && v > max);
      inp.classList.toggle("input-oos", bad);
      inp.classList.toggle("input-ok", !bad);
    });
  });
}

function renderAlertsHtml(alerts) {
  if (!alerts || !alerts.length) return "";
  return `<div class="rec-alerts">${alerts.map((a) => escapeHtml(a)).join("<br/>")}</div>`;
}

async function loadSettings() {
  state.settings = await api("/api/settings");
  renderSettingsUI();
}

async function loadCoas() {
  const rows = await api("/api/coas");
  state.coas = rows || [];

  const paintCoas = state.coas.filter((c) => c.material_type === "PAINT");
  const xylCoas = state.coas.filter((c) => c.material_type === "XYLENE");

  const pSel = document.getElementById("b-drum-coa-pick");
  if (pSel) {
    pSel.innerHTML =
      '<option value="">-- Pilih Batch Drum --</option>' +
      paintCoas
        .map(
          (c) =>
            `<option value="${escapeHtml(c.batch_no)}">${escapeHtml(c.batch_no)} (FC4 ${c.fc4_viscosity_sec ?? "-"}s / ${c.solids_pct ?? "-"}%)</option>`
        )
        .join("");
  }

  const xSel = document.getElementById("b-xylene-coa-pick");
  if (xSel) {
    xSel.innerHTML =
      '<option value="">-- Pilih Lot CoA Xylene --</option>' +
      xylCoas
        .map(
          (c) =>
            `<option value="${escapeHtml(c.batch_no)}">${escapeHtml(c.batch_no)} (Purity ${c.purity_pct ?? "-"}%)</option>`
        )
        .join("");
  }

  const wrap = document.getElementById("list-coas");
  if (wrap) {
    if (!state.coas.length) {
      wrap.innerHTML = '<div class="empty-msg">Belum ada CoA tersimpan.</div>';
    } else {
      wrap.innerHTML = state.coas
        .map((c) => {
          const spec =
            c.material_type === "PAINT"
              ? `FC4: ${c.fc4_viscosity_sec ?? "-"} dtk | Solids: ${c.solids_pct ?? "-"}%`
              : `Purity: ${c.purity_pct ?? "-"}% | Air: ${c.moisture_pct ?? "-"}%`;
          return `
          <div class="rec-item">
            <div class="rec-top">
              <span>[${escapeHtml(c.material_type)}] ${escapeHtml(c.batch_no)}</span>
              <span class="badge ${c.qc_result === "FAIL" ? "badge-alert" : "badge-ok"}">${escapeHtml(c.qc_result || "PASS")}</span>
            </div>
            <div>${escapeHtml(c.product_name || c.supplier || "-")} — ${spec}</div>
          </div>`;
        })
        .join("");
    }
  }
}

function updateSelectedCoaBadge() {
  const badge = document.getElementById("b-coa-badge");
  if (!badge) return;
  const drumNo = document.getElementById("b-drum").value.trim();
  const c = state.coas.find((x) => x.material_type === "PAINT" && x.batch_no === drumNo);
  if (c) {
    badge.textContent = `✓ CoA ${c.batch_no}: FC4 ${c.fc4_viscosity_sec ?? "-"} dtk | Solids ${c.solids_pct ?? "-"}% | ${c.qc_result || "PASS"}`;
    badge.classList.remove("hidden");
  } else {
    badge.classList.add("hidden");
  }
}

async function loadBatches() {
  const rows = await api(`/api/batches?prod_date=${encodeURIComponent(getCtxDate())}&shift=${state.shift}`);
  const wrap = document.getElementById("list-batches");
  if (!rows.length) {
    wrap.innerHTML = '<div class="empty-msg">Belum ada data hari ini.</div>';
    return;
  }
  wrap.innerHTML = rows
    .map(
      (r) => `
    <div class="rec-item">
      <div class="rec-top">
        <span>${escapeHtml(r.kode_adonan)} (Drum ${escapeHtml(r.drum_batch_no || "-")})</span>
        <span class="badge ${r.status === "ALERT" ? "badge-alert" : "badge-ok"}">${r.status === "ALERT" ? "PERLU CEK" : "AMAN"}</span>
      </div>
      <div>${r.paint_batch_kg || "-"} kg cat | ${r.xylene_added_l || "-"} L Xylene (${escapeHtml(r.xylene_type || "-")}) | NK: ${r.nk_mix_top ?? "-"} / ${r.nk_mix_mid ?? "-"} dtk</div>
      ${renderAlertsHtml(r.alerts)}
    </div>`
    )
    .join("");
}

async function loadLineChecks() {
  const rows = await api(`/api/line-checks?prod_date=${encodeURIComponent(getCtxDate())}&shift=${state.shift}`);
  const wrap = document.getElementById("list-line");
  if (!rows.length) {
    wrap.innerHTML = '<div class="empty-msg">Belum ada data hari ini.</div>';
    return;
  }
  wrap.innerHTML = rows
    .map(
      (r) => `
    <div class="rec-item">
      <div class="rec-top">
        <span>${escapeHtml(r.hour_slot)} — ${escapeHtml(r.kode_adonan || "-")}</span>
        <span class="badge ${r.alerts.length ? "badge-alert" : "badge-ok"}">${r.alerts.length ? "PERLU CEK" : "AMAN"}</span>
      </div>
      <div>NK Bak: <strong>${r.nk_bak_sec ?? "-"} dtk</strong> | Suhu: ${r.booth_temp_c ?? "-"}°C | RH: ${r.booth_rh_pct ?? "-"}% | Tirai: ${escapeHtml(r.curtain_status || "-")}</div>
      ${renderAlertsHtml(r.alerts)}
    </div>`
    )
    .join("");
}

async function loadQcLogs() {
  const rows = await api(`/api/qc-logs?prod_date=${encodeURIComponent(getCtxDate())}&shift=${state.shift}`);
  const wrap = document.getElementById("list-qc");
  if (!rows.length) {
    wrap.innerHTML = '<div class="empty-msg">Belum ada data hari ini.</div>';
    return;
  }
  wrap.innerHTML = rows
    .map(
      (r) => `
    <div class="rec-item">
      <div class="rec-top">
        <span>${escapeHtml(r.hour_slot)} — ${escapeHtml(r.sku || "-")} ${r.is_rework ? "(Ulang)" : ""}</span>
        <span class="badge ${r.alerts.length ? "badge-alert" : "badge-ok"}">${r.qty_total} pcs</span>
      </div>
      <div>A:${r.qty_a} | B:${r.qty_b} | C:${r.qty_c} | <strong>D:${r.qty_d} | E:${r.qty_e}</strong> | Pecah:${r.qty_pecah}</div>
      ${renderAlertsHtml(r.alerts)}
    </div>`
    )
    .join("");
}

async function loadProcessControl() {
  const rows = await api(`/api/process-control?prod_date=${encodeURIComponent(getCtxDate())}&shift=${state.shift}`);
  const wrap = document.getElementById("list-pc");
  if (!rows.length) {
    wrap.innerHTML = '<div class="empty-msg">Belum ada data hari ini.</div>';
    return;
  }
  wrap.innerHTML = rows
    .map(
      (r) => `
    <div class="rec-item">
      <div class="rec-top">
        <span>${escapeHtml(r.hour_slot)} — ${escapeHtml(r.station)}</span>
        <span class="badge ${r.out_of_spec.length ? "badge-alert" : "badge-ok"}">${r.out_of_spec.length ? "PERLU CEK" : "AMAN"}</span>
      </div>
      <div>${Object.entries(r.metrics || {}).slice(0, 5).map(([k, v]) => `${escapeHtml(k)}: ${escapeHtml(v)}`).join(" | ")}</div>
      ${renderAlertsHtml(r.out_of_spec)}
    </div>`
    )
    .join("");
}

async function loadAnalytics() {
  const d = getCtxDate();
  const [summary, weekly, patternData, batchComp, cases] = await Promise.all([
    api(`/api/analytics/summary?prod_date=${encodeURIComponent(d)}&shift=${state.shift}`),
    api("/api/analytics/weekly-trials"),
    api("/api/analytics/patterns"),
    api("/api/analytics/batch-comparison"),
    api("/api/cases"),
  ]);

  const k = summary.kpis;
  document.getElementById("kpi-a").textContent = `${k.grade_a_pct}%`;
  document.getElementById("kpi-ab").textContent = `${k.good_ab_pct}%`;
  document.getElementById("kpi-de").textContent = `${k.crater_de_pct}%`;
  document.getElementById("kpi-fp").textContent = k.first_pass.total;
  document.getElementById("kpi-rw").textContent = k.rework.total;
  document.getElementById("kpi-nk").textContent = k.avg_nk_bak !== null ? `${k.avg_nk_bak}s` : "-";

  document.getElementById("suggestions-list").innerHTML = (summary.suggestions || [])
    .map(
      (s) => `
    <div class="sugg-card sugg-${s.severity}">
      <strong>${escapeHtml(s.title)}</strong><br/>${escapeHtml(s.detail)}
    </div>`
    )
    .join("");

  const tBody = document.querySelector("#timeline-table tbody");
  tBody.innerHTML = summary.timeline.length
    ? summary.timeline
        .map(
          (t) => `
        <tr>
          <td>${escapeHtml(t.hour_slot)}</td>
          <td>${escapeHtml(t.kode_adonan || "-")}${t.is_transition ? " ⇄" : ""}</td>
          <td>${t.nk_bak_sec ?? "-"}</td>
          <td>${t.booth_temp_c ?? "-"}°/${t.booth_rh_pct ?? "-"}%</td>
          <td>${t.qc_a}/${t.qc_b}/${t.qc_c}/<strong>${t.qc_d}/${t.qc_e}</strong></td>
          <td>${t.alert_count ? `<span class="badge badge-alert">${t.alert_count}</span>` : '<span class="badge badge-ok">AMAN</span>'}</td>
        </tr>`
        )
        .join("")
    : '<tr><td colspan="6">Belum ada data pada tanggal/shift ini.</td></tr>';

  document.getElementById("weekly-rec").textContent = weekly.recommendation || "";
  const wBody = document.querySelector("#weekly-table tbody");
  wBody.innerHTML = weekly.weeks.length
    ? weekly.weeks
        .map(
          (w) => `
        <tr>
          <td><strong>${escapeHtml(w.week_code)}</strong></td>
          <td>${w.target_nk_sec ?? "-"}</td>
          <td>${w.avg_nk_bak ?? "-"}</td>
          <td>${w.avg_xylene_per_130kg ?? "-"}</td>
          <td>${w.grade_a_pct}%</td>
          <td>${w.crater_de_pct}%</td>
          <td>${escapeHtml(w.verdict)}</td>
        </tr>`
        )
        .join("")
    : '<tr><td colspan="7">Belum ada data mingguan.</td></tr>';

  document.getElementById("batch-comp-insight").textContent = batchComp.insight || "";
  const dBody = document.querySelector("#drum-comp-table tbody");
  dBody.innerHTML = (batchComp.paint_drums || []).length
    ? batchComp.paint_drums
        .map(
          (r) => `
        <tr>
          <td><strong>${escapeHtml(r.drum_batch_no)}</strong> ${r.has_coa ? "✓" : "⚠"}</td>
          <td>${r.has_coa ? `${r.coa_fc4_sec ?? "-"}s / ${r.coa_solids_pct ?? "-"}%` : "Belum ada CoA"}</td>
          <td>${r.avg_xylene_per_130kg ?? "-"}</td>
          <td>${r.first_pass_total}</td>
          <td>${r.grade_a_pct}%</td>
          <td>${r.crater_de_pct}%</td>
          <td>${escapeHtml(r.verdict)}</td>
        </tr>`
        )
        .join("")
    : '<tr><td colspan="7">Belum ada data batch drum.</td></tr>';

  const xBody = document.querySelector("#xylene-comp-table tbody");
  xBody.innerHTML = (batchComp.xylene_lots || []).length
    ? batchComp.xylene_lots
        .map(
          (r) => `
        <tr>
          <td><strong>${escapeHtml(r.xylene_lot)}</strong></td>
          <td>${escapeHtml(r.xylene_type)}</td>
          <td>${r.has_coa ? `${r.coa_purity_pct ?? "-"}%` : "-"}</td>
          <td>${r.first_pass_total}</td>
          <td>${r.grade_a_pct}%</td>
          <td>${r.crater_de_pct}%</td>
        </tr>`
        )
        .join("")
    : '<tr><td colspan="6">Belum ada data lot Xylene.</td></tr>';

  document.getElementById("patterns-list").innerHTML = (patternData.patterns || [])
    .map(
      (p) => `
    <div class="sugg-card sugg-${p.severity}">
      <strong>${escapeHtml(p.factor)}</strong> — ${escapeHtml(p.impact)}<br/>
      <span>${escapeHtml(p.finding)}</span>
    </div>`
    )
    .join("");

  const cWrap = document.getElementById("list-cases");
  cWrap.innerHTML = cases.length
    ? cases
        .map(
          (c) => `
        <div class="rec-item">
          <div class="rec-top">
            <span>${escapeHtml(c.symptom_category)} ${c.sku ? `(${escapeHtml(c.sku)})` : ""}</span>
            <span class="badge badge-ok">${escapeHtml(c.prod_date)}</span>
          </div>
          <div><strong>Akar:</strong> ${escapeHtml(c.root_cause)}</div>
          <div><strong>Tindakan:</strong> ${escapeHtml(c.action_taken)}</div>
          ${c.result_evaluation ? `<div><strong>Hasil:</strong> ${escapeHtml(c.result_evaluation)}</div>` : ""}
        </div>`
        )
        .join("")
    : '<div class="empty-msg">Belum ada kasus tersimpan.</div>';
}

async function refreshCurrentView() {
  if (state.mode === "supervisor") {
    if (state.supTab === "analisis") await loadAnalytics();
    else if (state.supTab === "coa") await loadCoas();
  } else {
    if (state.activeTab === "adonan") await Promise.all([loadCoas(), loadBatches()]);
    else if (state.activeTab === "line") await loadLineChecks();
    else if (state.activeTab === "qc") await loadQcLogs();
    else if (state.activeTab === "proses") await loadProcessControl();
  }
}

function setMode(nextMode) {
  state.mode = nextMode;
  const isSup = nextMode === "supervisor";
  document.body.classList.toggle("supervisor-mode", isSup);
  document.getElementById("operator-shell").classList.toggle("hidden", isSup);
  document.getElementById("operator-nav").classList.toggle("hidden", isSup);
  document.getElementById("supervisor-shell").classList.toggle("hidden", !isSup);

  const btn = document.getElementById("btn-toggle-mode");
  btn.textContent = isSup ? "👷 Operator" : "📊 Pengawas";
  btn.classList.toggle("in-supervisor", isSup);
  document.getElementById("mode-subtitle").textContent = isSup ? "Mode Pengawas" : "Mode Operator";

  refreshCurrentView();
}

function wireChoiceGroups() {
  document.querySelectorAll("[data-target]").forEach((group) => {
    const targetId = group.dataset.target;
    group.querySelectorAll(".chip-btn").forEach((btn) => {
      btn.addEventListener("click", () => {
        group.querySelectorAll(".chip-btn").forEach((x) => x.classList.remove("active"));
        btn.classList.add("active");
        document.getElementById(targetId).value = btn.dataset.val;
        if (targetId === "b-kg" || targetId === "b-xtype") updateBatchLiveWarning();
        if (targetId === "q-rework") updateQcLiveState();
      });
    });
  });
}

document.addEventListener("DOMContentLoaded", async () => {
  document.getElementById("ctx-date").value = todayIso();
  populateHourSelects();
  buildQcCounters();
  wireChoiceGroups();
  renderStationFields("WASHING");
  await loadSettings();
  suggestKodeAdonan();
  await Promise.all([loadCoas(), loadBatches()]);

  // Operator <-> Supervisor mode switch
  document.getElementById("btn-toggle-mode").addEventListener("click", () => {
    setMode(state.mode === "operator" ? "supervisor" : "operator");
  });

  // Supervisor sub-tabs
  document.querySelectorAll(".sup-btn").forEach((btn) => {
    btn.addEventListener("click", async () => {
      state.supTab = btn.dataset.sup;
      document.querySelectorAll(".sup-btn").forEach((x) => x.classList.remove("active"));
      btn.classList.add("active");
      document.querySelectorAll(".sup-panel").forEach((p) => p.classList.remove("active"));
      document.getElementById(`sup-${state.supTab}`).classList.add("active");
      await refreshCurrentView();
    });
  });

  // Context date & shift
  document.getElementById("ctx-date").addEventListener("change", () => {
    suggestKodeAdonan();
    clearOpFeedback();
    refreshCurrentView();
  });
  document.querySelectorAll(".shift-btn").forEach((btn) => {
    btn.addEventListener("click", () => {
      document.querySelectorAll(".shift-btn").forEach((x) => x.classList.remove("active"));
      btn.classList.add("active");
      state.shift = btn.dataset.shift;
      clearOpFeedback();
      refreshCurrentView();
    });
  });

  // Operator bottom navigation
  document.querySelectorAll(".nav-btn").forEach((btn) => {
    btn.addEventListener("click", async () => {
      state.activeTab = btn.dataset.tab;
      document.querySelectorAll(".nav-btn").forEach((x) => x.classList.remove("active"));
      btn.classList.add("active");
      document.querySelectorAll(".tab-panel").forEach((p) => p.classList.remove("active"));
      document.getElementById(`tab-${state.activeTab}`).classList.add("active");
      clearOpFeedback();
      window.scrollTo({ top: 0, behavior: "smooth" });
      await refreshCurrentView();
    });
  });

  // SKU thickness filter pills
  document.querySelectorAll("#sku-thickness-filters .chip-btn").forEach((btn) => {
    btn.addEventListener("click", () => {
      document.querySelectorAll("#sku-thickness-filters .chip-btn").forEach((x) => x.classList.remove("active"));
      btn.classList.add("active");
      state.skuFilter = btn.dataset.thick;
      renderSkuChips();
    });
  });

  // Simplified Pre-paint Pinpoint toggle on Line Cat
  document.querySelectorAll("#l-pinpoint-toggle .chip-btn").forEach((btn) => {
    btn.addEventListener("click", () => {
      document.querySelectorAll("#l-pinpoint-toggle .chip-btn").forEach((x) => x.classList.remove("active"));
      btn.classList.add("active");
      const has = btn.dataset.pp === "1";
      document.getElementById("l-pinpoint-wrap").classList.toggle("hidden", !has);
      document.getElementById("l-pinpoint").value = has ? "1" : "0";
    });
  });

  // CoA quick-pick linking on Adonan
  document.getElementById("b-drum-coa-pick").addEventListener("change", (e) => {
    if (!e.target.value) return;
    document.getElementById("b-drum").value = e.target.value;
    const coa = state.coas.find((c) => c.material_type === "PAINT" && c.batch_no === e.target.value);
    if (coa && coa.prod_date) document.getElementById("b-drum-date").value = coa.prod_date;
    updateSelectedCoaBadge();
  });
  document.getElementById("b-xylene-coa-pick").addEventListener("change", (e) => {
    if (e.target.value) document.getElementById("b-xserial").value = e.target.value;
  });
  document.getElementById("b-drum").addEventListener("input", updateSelectedCoaBadge);

  // Batch live warnings
  document.getElementById("btn-suggest-kode").addEventListener("click", suggestKodeAdonan);
  document.getElementById("b-kg").addEventListener("input", updateBatchLiveWarning);
  document.getElementById("b-xylene").addEventListener("input", updateBatchLiveWarning);

  // Pail -> Liter helper
  document.getElementById("l-pails").addEventListener("input", (e) => {
    const pails = parseFloat(e.target.value) || 0;
    const pl = state.settings ? state.settings.pail_liters : 17;
    document.getElementById("l-pails-liter").textContent = `${pails} pail = ${(pails * pl).toFixed(1)} Liter`;
  });

  // Station selector (2x3 grid)
  document.querySelectorAll(".st-btn").forEach((btn) => {
    btn.addEventListener("click", () => {
      document.querySelectorAll(".st-btn").forEach((x) => x.classList.remove("active"));
      btn.classList.add("active");
      renderStationFields(btn.dataset.st);
    });
  });

  // Submit Batch (FRM-PM-01)
  document.getElementById("form-batch").addEventListener("submit", async (e) => {
    e.preventDefault();
    const numOrNull = (id) => (document.getElementById(id).value === "" ? null : parseFloat(document.getElementById(id).value));
    try {
      const saved = await api("/api/batches", {
        method: "POST",
        body: JSON.stringify({
          prod_date: getCtxDate(),
          shift: state.shift,
          kode_adonan: document.getElementById("b-kode").value.trim(),
          drum_batch_no: document.getElementById("b-drum").value.trim() || null,
          drum_prod_date: document.getElementById("b-drum-date").value.trim() || null,
          paint_batch_kg: numOrNull("b-kg"),
          xylene_added_l: numOrNull("b-xylene"),
          xylene_type: document.getElementById("b-xtype").value,
          xylene_serial: document.getElementById("b-xserial").value.trim() || null,
          booth_temp_c: numOrNull("b-temp"),
          rest_minutes: numOrNull("b-rest"),
          nk_mix_top: numOrNull("b-nk-top"),
          nk_mix_mid: numOrNull("b-nk-mid"),
          dipstick_sludge_ok: document.getElementById("b-dipstick").checked,
          filtered_100_150_mesh: document.getElementById("b-filter").checked,
          notes: document.getElementById("b-notes").value.trim() || null,
        }),
      });
      if (saved.alerts.length) {
        showOpFeedback("alert", "✓ Tersimpan — PERHATIAN! Ada Peringatan:", saved.alerts);
      } else {
        showOpFeedback("ok", "✓ DATA ADONAN TERSIMPAN (AMAN)");
      }
      toast("Adonan tersimpan!");
      await loadSettings();
      await loadBatches();
    } catch (err) {
      showOpFeedback("alert", "✗ Gagal menyimpan adonan", [err.message]);
      toast(`Gagal: ${err.message}`, true);
    }
  });

  // Submit Line Check (FRM-PM-03)
  document.getElementById("form-line").addEventListener("submit", async (e) => {
    e.preventDefault();
    const numOrNull = (id) => (document.getElementById(id).value === "" ? null : parseFloat(document.getElementById(id).value));
    const checklist = {};
    document.querySelectorAll(".sc-item").forEach((cb) => {
      checklist[cb.dataset.k] = cb.checked;
    });
    try {
      const saved = await api("/api/line-checks", {
        method: "POST",
        body: JSON.stringify({
          prod_date: getCtxDate(),
          shift: state.shift,
          hour_slot: document.getElementById("l-hour").value,
          kode_adonan: document.getElementById("l-kode").value.trim() || null,
          is_transition: document.getElementById("l-transition").checked,
          pails_loaded_tong: numOrNull("l-pails"),
          pre_paint_pinpoints: parseInt(document.getElementById("l-pinpoint").value, 10) || 0,
          nk_tong_sec: numOrNull("l-nk-tong"),
          nk_bak_sec: numOrNull("l-nk-bak"),
          booth_temp_c: numOrNull("l-temp"),
          booth_rh_pct: numOrNull("l-rh"),
          xylene_topup_l: parseFloat(document.getElementById("l-xtop").value) || 0,
          xylene_type: document.getElementById("l-xtype").value,
          oven_ch4_temp_c: numOrNull("l-ch4"),
          curtain_status: document.getElementById("l-curtain").value,
          startup_checklist: checklist,
          notes: document.getElementById("l-notes").value.trim() || null,
        }),
      });
      if (saved.alerts.length) {
        showOpFeedback("alert", "✓ Tersimpan — PERLU DICEK:", saved.alerts);
      } else {
        showOpFeedback("ok", "✓ CEK LINE CAT TERSIMPAN (AMAN)");
      }
      toast("Cek Line Cat tersimpan!");
      await loadSettings();
      await loadLineChecks();
    } catch (err) {
      showOpFeedback("alert", "✗ Gagal menyimpan", [err.message]);
      toast(`Gagal: ${err.message}`, true);
    }
  });

  // Submit QC Log (FRM-QCC-04)
  document.getElementById("form-qc").addEventListener("submit", async (e) => {
    e.preventDefault();
    const bd = {};
    document.querySelectorAll("#defect-c-grid input").forEach((inp) => {
      const v = parseInt(inp.value, 10) || 0;
      if (v > 0) bd[inp.dataset.def] = v;
    });
    const intVal = (id) => Math.max(0, parseInt(document.getElementById(id).value, 10) || 0);
    try {
      const saved = await api("/api/qc-logs", {
        method: "POST",
        body: JSON.stringify({
          prod_date: getCtxDate(),
          shift: state.shift,
          hour_slot: document.getElementById("q-hour").value,
          sku: document.getElementById("q-sku").value.trim(),
          kode_adonan: document.getElementById("q-kode").value.trim() || null,
          is_rework: document.getElementById("q-rework").value === "1",
          qty_a: intVal("qty_a"),
          qty_b: intVal("qty_b"),
          qty_c: intVal("qty_c"),
          qty_d: intVal("qty_d"),
          qty_e: intVal("qty_e"),
          qty_pecah: intVal("qty_pecah"),
          defect_c_breakdown: bd,
          pre_paint_pinpoint_check: document.getElementById("q-pinpoint").value,
          problem_note: document.getElementById("q-problem").value.trim() || null,
          action_note: document.getElementById("q-action").value.trim() || null,
        }),
      });
      if (saved.alerts.length) {
        showOpFeedback("alert", "✓ Tersimpan — SEGERA LAPOR PENGAWAS:", saved.alerts);
      } else {
        showOpFeedback("ok", `✓ LAPORAN QC TERSIMPAN (${saved.qty_total} pcs)`);
      }
      toast("Laporan QC tersimpan!");
      QC_GRADES.forEach((g) => (document.getElementById(g.key).value = 0));
      document.querySelectorAll("#defect-c-grid input").forEach((inp) => (inp.value = 0));
      updateQcLiveState();
      await loadQcLogs();
    } catch (err) {
      showOpFeedback("alert", "✗ Gagal menyimpan QC", [err.message]);
      toast(`Gagal: ${err.message}`, true);
    }
  });

  // Submit Process Control
  document.getElementById("form-pc").addEventListener("submit", async (e) => {
    e.preventDefault();
    const metrics = {};
    document.querySelectorAll("#pc-dynamic-fields [data-pckey]").forEach((el) => {
      if (el.value === "") return;
      metrics[el.dataset.pckey] = el.type === "number" ? parseFloat(el.value) : el.value;
    });
    try {
      const saved = await api("/api/process-control", {
        method: "POST",
        body: JSON.stringify({
          prod_date: getCtxDate(),
          shift: state.shift,
          hour_slot: document.getElementById("p-hour").value,
          station: state.currentStation,
          metrics,
          issue_note: document.getElementById("p-issue").value.trim() || null,
          action_note: document.getElementById("p-action").value.trim() || null,
        }),
      });
      if (saved.out_of_spec.length) {
        showOpFeedback("warn", `✓ Tersimpan — ${saved.out_of_spec.length} Angka Di Luar Target:`, saved.out_of_spec);
      } else {
        showOpFeedback("ok", `✓ CEK ${state.currentStation} TERSIMPAN (AMAN)`);
      }
      toast("Cek mesin tersimpan!");
      await loadProcessControl();
    } catch (err) {
      showOpFeedback("alert", "✗ Gagal menyimpan cek mesin", [err.message]);
      toast(`Gagal: ${err.message}`, true);
    }
  });

  // Supervisor: Scan CoA PDF/Photo via Gemini
  document.getElementById("btn-scan-coa").addEventListener("click", async () => {
    const fileInp = document.getElementById("coa-file");
    const msgBox = document.getElementById("coa-scan-msg");
    if (!fileInp.files || !fileInp.files.length) {
      toast("Pilih file PDF atau foto CoA dulu!", true);
      return;
    }
    const fd = new FormData();
    fd.append("file", fileInp.files[0]);
    msgBox.textContent = "Membaca dokumen CoA dengan Gemini...";
    msgBox.classList.remove("hidden");
    try {
      const res = await fetch("/api/coas/scan", { method: "POST", body: fd });
      const data = await res.json();
      if (!res.ok) throw new Error(data.detail || `HTTP ${res.status}`);
      msgBox.textContent = data.message || "Selesai.";
      document.getElementById("details-coa-form").open = true;
      const ex = data.extracted || {};
      if (ex.material_type) document.getElementById("coa-type").value = ex.material_type;
      if (ex.batch_no) document.getElementById("coa-batch").value = ex.batch_no;
      if (ex.supplier) document.getElementById("coa-supplier").value = ex.supplier;
      if (ex.product_name) document.getElementById("coa-product").value = ex.product_name;
      if (ex.prod_date) document.getElementById("coa-prod-date").value = ex.prod_date;
      if (ex.inspection_date) document.getElementById("coa-insp-date").value = ex.inspection_date;
      if (ex.fc4_viscosity_sec != null) document.getElementById("coa-fc4").value = ex.fc4_viscosity_sec;
      if (ex.solids_pct != null) document.getElementById("coa-solids").value = ex.solids_pct;
      if (ex.density_kg_l != null) document.getElementById("coa-density").value = ex.density_kg_l;
      if (ex.purity_pct != null) document.getElementById("coa-purity").value = ex.purity_pct;
      if (ex.moisture_pct != null) document.getElementById("coa-moisture").value = ex.moisture_pct;
      if (ex.qc_result) document.getElementById("coa-result").value = ex.qc_result;
      if (ex.notes) document.getElementById("coa-notes").value = ex.notes;
      toast(data.status === "ok" ? "CoA terbaca! Cek lalu Simpan." : "Isi manual CoA dibuka.");
    } catch (err) {
      msgBox.textContent = `Gagal scan: ${err.message}`;
      toast(`Gagal scan: ${err.message}`, true);
    }
  });

  // Supervisor: Save CoA
  document.getElementById("form-coa").addEventListener("submit", async (e) => {
    e.preventDefault();
    const numOrNull = (id) => (document.getElementById(id).value === "" ? null : parseFloat(document.getElementById(id).value));
    try {
      await api("/api/coas", {
        method: "POST",
        body: JSON.stringify({
          material_type: document.getElementById("coa-type").value,
          batch_no: document.getElementById("coa-batch").value.trim(),
          supplier: document.getElementById("coa-supplier").value.trim() || null,
          product_name: document.getElementById("coa-product").value.trim() || null,
          prod_date: document.getElementById("coa-prod-date").value.trim() || null,
          inspection_date: document.getElementById("coa-insp-date").value.trim() || null,
          fc4_viscosity_sec: numOrNull("coa-fc4"),
          solids_pct: numOrNull("coa-solids"),
          density_kg_l: numOrNull("coa-density"),
          purity_pct: numOrNull("coa-purity"),
          moisture_pct: numOrNull("coa-moisture"),
          qc_result: document.getElementById("coa-result").value,
          source: "manual_or_scan",
          notes: document.getElementById("coa-notes").value.trim() || null,
        }),
      });
      document.getElementById("form-coa").reset();
      toast("CoA tersimpan!");
      await loadCoas();
      updateSelectedCoaBadge();
    } catch (err) {
      toast(`Gagal simpan CoA: ${err.message}`, true);
    }
  });

  // Supervisor: Analytics & Demo Seed
  document.getElementById("btn-refresh-analytics").addEventListener("click", loadAnalytics);
  document.getElementById("btn-seed-demo").addEventListener("click", async () => {
    const res = await api("/api/demo/seed", { method: "POST" });
    document.getElementById("ctx-date").value = "2026-12-22";
    state.shift = "I";
    document.querySelectorAll(".shift-btn").forEach((x) => x.classList.toggle("active", x.dataset.shift === "I"));
    toast(res.message);
    await loadSettings();
    await loadAnalytics();
  });

  // Supervisor: AI Ask (Multi-Agent)
  const riskBadgeClass = (risk) => (risk === "TINGGI" ? "badge-alert" : risk === "SEDANG" ? "badge-warn" : "badge-ok");
  const modeLabel = (mode) =>
    mode === "gemini_api" ? "Gemini API Aktif" : mode === "vertex_ai" ? "Vertex AI Aktif" : "Multi-Agent Lokal";

  const runAsk = async (q) => {
    if (!q) return;
    const out = document.getElementById("ask-answer");
    const specGrid = document.getElementById("specialists-grid");
    out.textContent = "Menganalisis data Washing/Sputtering Al + Cat/Oven + Lead QC Engineer...";
    out.classList.remove("hidden");
    try {
      const res = await api("/ask", {
        method: "POST",
        body: JSON.stringify({ question: q, prod_date: getCtxDate(), shift: state.shift }),
      });
      out.textContent = res.answer;
      document.getElementById("agent-mode-pill").textContent = modeLabel(res.mode);
      if (res.specialists) {
        const sp = res.specialists.sputter_washing;
        const po = res.specialists.paint_oven;
        specGrid.innerHTML = `
          <div class="spec-card">
            <div class="spec-card-head">
              <span>Washing &amp; Sputter Al</span>
              <span class="badge ${riskBadgeClass(sp.risk)}">${escapeHtml(sp.risk)}</span>
            </div>
            <div>${escapeHtml(sp.summary)}</div>
          </div>
          <div class="spec-card">
            <div class="spec-card-head">
              <span>Cat AL-956 &amp; Oven</span>
              <span class="badge ${riskBadgeClass(po.risk)}">${escapeHtml(po.risk)}</span>
            </div>
            ${po.likely_mechanism ? `<span class="spec-mech">${escapeHtml(po.likely_mechanism)}</span>` : ""}
            <div>${escapeHtml(po.summary)}</div>
          </div>`;
        specGrid.classList.remove("hidden");
      }
    } catch (err) {
      out.textContent = `Gagal meminta analisis: ${err.message}`;
    }
  };
  document.getElementById("btn-ask").addEventListener("click", () => runAsk(document.getElementById("ask-input").value.trim()));
  document.querySelectorAll(".quick-prompts .chip-btn").forEach((btn) => {
    btn.addEventListener("click", () => {
      document.getElementById("ask-input").value = btn.dataset.q;
      runAsk(btn.dataset.q);
    });
  });

  // Supervisor: Save Solved Case
  document.getElementById("form-case").addEventListener("submit", async (e) => {
    e.preventDefault();
    try {
      await api("/api/cases", {
        method: "POST",
        body: JSON.stringify({
          prod_date: getCtxDate(),
          shift: state.shift,
          symptom_category: document.getElementById("c-cat").value,
          sku: document.getElementById("c-sku").value.trim() || null,
          kode_adonan: state.settings ? state.settings.active_kode_adonan || null : null,
          root_cause: document.getElementById("c-root").value.trim(),
          action_taken: document.getElementById("c-action").value.trim(),
          result_evaluation: document.getElementById("c-eval").value.trim() || null,
        }),
      });
      document.getElementById("form-case").reset();
      toast("Kasus tersimpan ke memori AI!");
      await loadAnalytics();
    } catch (err) {
      toast(`Gagal simpan kasus: ${err.message}`, true);
    }
  });

  // Supervisor: Save Settings
  document.getElementById("form-settings").addEventListener("submit", async (e) => {
    e.preventDefault();
    const skus = document.getElementById("s-skus").value.split(",").map((s) => s.trim()).filter(Boolean);
    try {
      state.settings = await api("/api/settings", {
        method: "PUT",
        body: JSON.stringify({
          weekly_target_nk_sec: parseFloat(document.getElementById("s-nk").value),
          weekly_target_nk_tol: parseFloat(document.getElementById("s-tol").value),
          conveyor_lag_min: parseFloat(document.getElementById("s-lag").value),
          pail_liters: parseFloat(document.getElementById("s-pail").value),
          tong_kecil_pails: parseFloat(document.getElementById("s-tong").value),
          bak_cat_pails: parseFloat(document.getElementById("s-bak").value),
          sku_presets: skus,
        }),
      });
      renderSettingsUI();
      toast("Pengaturan tersimpan!");
    } catch (err) {
      toast(`Gagal simpan pengaturan: ${err.message}`, true);
    }
  });
});
