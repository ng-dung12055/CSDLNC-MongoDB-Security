/**
 * Static SVG + PNG figures for the extension experiments (for the Word report).
 * Palette: validated categorical slots (blue, orange, aqua, yellow, magenta, green)
 * in fixed order C0..C5; status colours only for the attack-matrix outcome, always
 * paired with an icon and a text label. Every figure has a companion table in the
 * report (contrast relief for the lighter slots).
 */
import { mkdir, readFile, writeFile } from "node:fs/promises";
import { existsSync } from "node:fs";
import { fileURLToPath } from "node:url";
import path from "node:path";
import sharp from "sharp";
import { rootDir } from "../../scripts/lib/config.mjs";

const OUT = path.join(rootDir, "benchmark", "extension", "charts");
const SERIES = ["#257de0", "#f47230", "#00b894", "#f2a600", "#ee7fac", "#008a17"];
const CONFIG_COLOR = { C0: SERIES[0], C1: SERIES[1], C2: SERIES[2], C3: SERIES[3], C4: SERIES[4], C5: SERIES[5] };
const INK = "#191919";
const INK2 = "#666666";
const GRID = "#e7e7e7";
const AXIS = "#c2c2c2";
const GOOD = "#0aac23";
const CRITICAL = "#dc3c3d";
const FONT = "Arial, Helvetica, sans-serif";

const esc = (value) => String(value).replaceAll("&", "&amp;").replaceAll("<", "&lt;").replaceAll(">", "&gt;").replaceAll('"', "&quot;");
const text = (x, y, value, { size = 14, fill = INK, anchor = "start", weight = 400, extra = "" } = {}) =>
  `<text x="${x}" y="${y}" font-family="${FONT}" font-size="${size}" font-weight="${weight}" fill="${fill}" text-anchor="${anchor}" ${extra}>${esc(value)}</text>`;
const fmt = (value, digits = 1) => Number(value).toLocaleString("vi-VN", { minimumFractionDigits: digits, maximumFractionDigits: digits });

function page(width, height, title, subtitle, body, source) {
  return `<svg xmlns="http://www.w3.org/2000/svg" width="${width}" height="${height}" viewBox="0 0 ${width} ${height}">
<rect width="100%" height="100%" fill="#ffffff"/>
${text(40, 44, title, { size: 24, weight: 700 })}
${subtitle ? text(40, 72, subtitle, { size: 15, fill: INK2 }) : ""}
${body}
${text(width - 24, height - 16, `Nguồn: ${source}`, { size: 11, fill: INK2, anchor: "end" })}
</svg>`;
}

function legend(x, y, items) {
  let cursor = x;
  return items.map(([label, color, shape = "rect"]) => {
    const mark = shape === "circle"
      ? `<circle cx="${cursor + 7}" cy="${y - 5}" r="6" fill="${color}"/>`
      : `<rect x="${cursor}" y="${y - 12}" width="14" height="14" rx="3" fill="${color}"/>`;
    const out = `${mark}${text(cursor + 20, y, label, { size: 13, fill: INK2 })}`;
    cursor += 34 + label.length * 7.2;
    return out;
  }).join("");
}

/** Rounded data-end bar anchored on the baseline (vertical). */
function vbar(x, y, w, h, color) {
  if (h <= 0) return "";
  const r = Math.min(4, w / 2, h);
  return `<path d="M${x},${y + h} V${y + r} Q${x},${y} ${x + r},${y} H${x + w - r} Q${x + w},${y} ${x + w},${y + r} V${y + h} Z" fill="${color}"/>`;
}
function hbar(x, y, w, h, color) {
  if (w <= 0) return "";
  const r = Math.min(4, h / 2, w);
  return `<path d="M${x},${y} H${x + w - r} Q${x + w},${y} ${x + w},${y + r} V${y + h - r} Q${x + w},${y + h} ${x + w - r},${y + h} H${x} Z" fill="${color}"/>`;
}

async function save(name, svg) {
  await writeFile(path.join(OUT, `${name}.svg`), svg, "utf8");
  await sharp(Buffer.from(svg), { density: 144 }).png().toFile(path.join(OUT, `${name}.png`));
  console.log(`chart ${name}`);
}

async function json(relative) {
  const file = path.join(rootDir, relative);
  return existsSync(file) ? JSON.parse(await readFile(file, "utf8")) : null;
}

// ---------- 1. attack matrix ----------
function attackMatrixChart(report) {
  const configs = Object.keys(report.matrix);
  const attacks = report.attacks;
  const left = 600, top = 120, cellW = 150, cellH = 52, gap = 4;
  const width = left + configs.length * (cellW + gap) + 40;
  const height = top + attacks.length * (cellH + gap) + 90;
  const parts = [];
  configs.forEach((config, c) => parts.push(text(left + c * (cellW + gap) + cellW / 2, top - 14, config, { size: 16, weight: 700, anchor: "middle" })));
  attacks.forEach((attack, r) => {
    const y = top + r * (cellH + gap);
    parts.push(text(40, y + 22, `${attack.id} · ${attack.threat}`, { size: 13, weight: 700 }));
    const title = attack.title.length > 68 ? `${attack.title.slice(0, 66)}…` : attack.title;
    parts.push(text(40, y + 41, title, { size: 13, fill: INK2 }));
    configs.forEach((config, c) => {
      const x = left + c * (cellW + gap);
      const blocked = report.matrix[config][attack.id].outcome === "BLOCKED";
      parts.push(`<rect x="${x}" y="${y}" width="${cellW}" height="${cellH}" rx="4" fill="${blocked ? "#e3f6e6" : "#fbe4e4"}"/>`);
      parts.push(`<circle cx="${x + 24}" cy="${y + cellH / 2}" r="10" fill="${blocked ? GOOD : CRITICAL}"/>`);
      parts.push(text(x + 24, y + cellH / 2 + 5, blocked ? "✓" : "✗", { size: 14, weight: 700, fill: "#ffffff", anchor: "middle" }));
      parts.push(text(x + 42, y + cellH / 2 + 5, blocked ? "Bị chặn" : "Thành công", { size: 14, weight: 700 }));
    });
  });
  const yTotal = top + attacks.length * (cellH + gap) + 30;
  parts.push(text(40, yTotal, "Số tấn công bị chặn", { size: 15, weight: 700 }));
  configs.forEach((config, c) => {
    const blocked = attacks.filter((attack) => report.matrix[config][attack.id].outcome === "BLOCKED").length;
    parts.push(text(left + c * (cellW + gap) + cellW / 2, yTotal, `${blocked}/${attacks.length}`, { size: 20, weight: 700, anchor: "middle" }));
  });
  return page(width, height, "Ma trận tấn công thực nghiệm C0–C5", "Mỗi ô: kết quả thật khi chạy tấn công trên cấu hình được dựng mới và seed cùng dataset", parts.join("\n"), "benchmark/extension/attack-matrix/attack-matrix.json");
}

// ---------- 2. forest plot, original 800 runs ----------
function forestOriginal(stats) {
  const comparisons = ["C1/C0", "C2/C1", "C3/C2", "C4/C3"];
  const names = { "C1/C0": "Authentication (C1/C0)", "C2/C1": "Least-privilege RBAC (C2/C1)", "C3/C2": "TLS (C3/C2)", "C4/C3": "Explicit CSFLE (C4/C3)" };
  const rows = [...new Set(stats.tests.map((t) => `${t.workloadId}c${t.concurrency}`))];
  const labelW = 90, panelW = 330, panelGap = 30, top = 130, rowH = 34;
  const width = 40 + labelW + comparisons.length * (panelW + panelGap) + 10;
  const height = top + rows.length * rowH + 110;
  const lo = -30, hi = 50;
  const parts = [];
  comparisons.forEach((comparison, p) => {
    const x0 = 40 + labelW + p * (panelW + panelGap);
    const sx = (v) => x0 + (Math.max(lo, Math.min(hi, v)) - lo) / (hi - lo) * panelW;
    parts.push(text(x0 + panelW / 2, top - 30, names[comparison], { size: 15, weight: 700, anchor: "middle" }));
    for (let v = lo; v <= hi; v += 10) {
      parts.push(`<line x1="${sx(v)}" y1="${top - 12}" x2="${sx(v)}" y2="${top + rows.length * rowH}" stroke="${v === 0 ? AXIS : GRID}" stroke-width="${v === 0 ? 1.5 : 1}"/>`);
      if (v % 20 === 0) parts.push(text(sx(v), top + rows.length * rowH + 20, `${v}%`, { size: 12, fill: INK2, anchor: "middle" }));
    }
    rows.forEach((row, r) => {
      const t = stats.tests.find((item) => item.comparison === comparison && `${item.workloadId}c${item.concurrency}` === row);
      const y = top + r * rowH + rowH / 2;
      const color = SERIES[0];
      parts.push(`<line x1="${sx(t.latencyChangeCi95LowPercent)}" y1="${y}" x2="${sx(t.latencyChangeCi95HighPercent)}" y2="${y}" stroke="${color}" stroke-width="2" stroke-linecap="round"/>`);
      parts.push(t.significantAt05
        ? `<circle cx="${sx(t.latencyChangePercent)}" cy="${y}" r="7" fill="${SERIES[1]}" stroke="#ffffff" stroke-width="2"/>`
        : `<circle cx="${sx(t.latencyChangePercent)}" cy="${y}" r="5" fill="#ffffff" stroke="${color}" stroke-width="2"/>`);
      if (p === 0) parts.push(text(40, y + 5, row.replace("c", " · c="), { size: 13, fill: INK2 }));
    });
    const layer = stats.layerSummary.find((item) => item.comparison === comparison);
    parts.push(text(x0 + panelW / 2, top + rows.length * rowH + 46, `Trung vị ${fmt(layer.medianLatencyChangePercent, 2)}%, CI95 bootstrap ${layer.medianLatencyChangeBootstrapCi95.replaceAll(".", ",")}`, { size: 12, fill: INK, anchor: "middle" }));
  });
  const legendY = height - 40;
  parts.push(`<circle cx="${47}" cy="${legendY - 5}" r="5" fill="#fff" stroke="${SERIES[0]}" stroke-width="2"/>${text(60, legendY, "Không có ý nghĩa sau Holm", { size: 13, fill: INK2 })}`);
  parts.push(`<circle cx="${287}" cy="${legendY - 5}" r="7" fill="${SERIES[1]}"/>${text(300, legendY, "Có ý nghĩa sau Holm (α = 0,05, 64 phép kiểm định)", { size: 13, fill: INK2 })}`);
  parts.push(text(720, legendY, "Thanh ngang: CI 95% Welch của thay đổi latency trung bình (n = 10 + 10 lần lặp)", { size: 13, fill: INK2 }));
  return page(width, height, "Thay đổi latency của từng lớp bảo mật – 64 phép kiểm định trên 800 raw run gốc", "Đơn vị phân tích: latency trung bình của từng lần lặp; trục x cắt ở −30%…+50%", parts.join("\n"), "benchmark/summary/statistical-tests.json");
}

// ---------- 3. layer summary: original vs RCBD ----------
function layerComparison(stats, rcbd) {
  const layers = [
    ["C1/C0", "Authentication"], ["C2/C1", "Least-privilege RBAC"], ["C3/C2", "TLS"], ["C4/C3", "Explicit CSFLE"], ["C5/C4", "Hardening C5"]
  ];
  const parse = (ci) => ci.replace(/[[\]]/g, "").split(";").map(Number);
  const width = 1280, height = 640, left = 260, right = 60, top = 130, rowH = 82;
  const lo = -10, hi = 20;
  const sx = (v) => left + (Math.max(lo, Math.min(hi, v)) - lo) / (hi - lo) * (width - left - right);
  const parts = [legend(left, 104, [["Nghiên cứu gốc (thứ tự cố định, 16 tổ hợp)", SERIES[0], "circle"], ["Tái lập RCBD (20 khối ngẫu nhiên, p50, 8 workload)", SERIES[1], "circle"]])];
  for (let v = lo; v <= hi; v += 5) {
    parts.push(`<line x1="${sx(v)}" y1="${top}" x2="${sx(v)}" y2="${top + layers.length * rowH}" stroke="${v === 0 ? AXIS : GRID}" stroke-width="${v === 0 ? 1.5 : 1}"/>`);
    parts.push(text(sx(v), top + layers.length * rowH + 22, `${v}%`, { size: 13, fill: INK2, anchor: "middle" }));
  }
  layers.forEach(([comparison, name], r) => {
    const y = top + r * rowH + rowH / 2;
    parts.push(text(40, y - 4, name, { size: 15, weight: 700 }));
    parts.push(text(40, y + 16, comparison, { size: 13, fill: INK2 }));
    const series = [
      [stats?.layerSummary.find((l) => l.comparison === comparison), "medianLatencyChangeBootstrapCi95", SERIES[0], -12],
      [rcbd?.layerSummary.find((l) => l.comparison === comparison), "bootstrapCi95", SERIES[1], 12]
    ];
    for (const [row, ciKey, color, dy] of series) {
      if (!row) continue;
      const [low, high] = parse(row[ciKey]);
      parts.push(`<line x1="${sx(low)}" y1="${y + dy}" x2="${sx(high)}" y2="${y + dy}" stroke="${color}" stroke-width="2.5" stroke-linecap="round"/>`);
      parts.push(`<circle cx="${sx(row.medianLatencyChangePercent)}" cy="${y + dy}" r="7" fill="${color}" stroke="#ffffff" stroke-width="2"/>`);
      parts.push(text(sx(high) + 10, y + dy + 5, `${fmt(row.medianLatencyChangePercent, 2)}%`, { size: 13, fill: INK }));
    }
  });
  parts.push(text(sx(0), top + layers.length * rowH + 46, "Thay đổi latency trung vị khi bổ sung lớp (%), thanh = CI 95% bootstrap", { size: 13, fill: INK2, anchor: "middle" }));
  return page(width, height, "Overhead theo lớp bảo mật: nghiên cứu gốc và bản tái lập RCBD", "Điểm = trung vị thay đổi latency giữa cấu hình liền kề; CI không chứa 0 ⇒ overhead nhất quán", parts.join("\n"), "statistical-tests.json, rcbd-analysis.json");
}

// ---------- 4. RCBD relative latency ----------
function rcbdRelative(rcbd) {
  const configs = rcbd.design.configs;
  const workloads = rcbd.design.workloads;
  const width = 1280, height = 680, left = 90, right = 40, top = 130, bottom = 90;
  const chartH = height - top - bottom;
  const values = workloads.map((w) => configs.map((c) => {
    const base = rcbd.descriptive.find((d) => d.config === "C0" && d.workload === w).medianP50LatencyMs;
    return 100 * rcbd.descriptive.find((d) => d.config === c && d.workload === w).medianP50LatencyMs / base;
  }));
  const max = Math.ceil(Math.max(...values.flat()) / 20) * 20;
  const sy = (v) => top + chartH - v / max * chartH;
  const groupW = (width - left - right) / workloads.length;
  const barW = (groupW * 0.8 - (configs.length - 1) * 2) / configs.length;
  const parts = [legend(left, 104, configs.map((c) => [c, CONFIG_COLOR[c]]))];
  for (let v = 0; v <= max; v += 20) {
    parts.push(`<line x1="${left}" y1="${sy(v)}" x2="${width - right}" y2="${sy(v)}" stroke="${v === 100 ? AXIS : GRID}" stroke-width="${v === 100 ? 1.5 : 1}" ${v === 100 ? 'stroke-dasharray="6 4"' : ""}/>`);
    parts.push(text(left - 10, sy(v) + 4, `${v}%`, { size: 12, fill: INK2, anchor: "end" }));
  }
  workloads.forEach((w, g) => {
    const gx = left + g * groupW + groupW * 0.1;
    values[g].forEach((v, i) => parts.push(vbar(gx + i * (barW + 2), sy(v), barW, sy(0) - sy(v), CONFIG_COLOR[configs[i]])));
    const c4 = values[g][configs.indexOf("C4")];
    parts.push(text(gx + groupW * 0.4, sy(Math.max(...values[g])) - 8, `C4 ${fmt(c4, 0)}%`, { size: 12, fill: INK, anchor: "middle" }));
    parts.push(text(left + g * groupW + groupW / 2, top + chartH + 24, w.replace("c", " · c="), { size: 13, anchor: "middle" }));
  });
  parts.push(`<line x1="${left}" y1="${sy(0)}" x2="${width - right}" y2="${sy(0)}" stroke="${AXIS}"/>`);
  parts.push(text(width / 2, height - 36, "Latency trung vị (p50) so với C0, trung vị qua các khối (C0 = 100%)", { size: 13, fill: INK2, anchor: "middle" }));
  return page(width, height, "Tái lập RCBD: latency p50 tương đối của C0–C5 theo workload", `${rcbd.design.blocks} khối × ${configs.length} cấu hình, thứ tự ngẫu nhiên trong mỗi khối; Intel i7-14700K`, parts.join("\n"), "benchmark/extension/rcbd/rcbd-analysis.json");
}

// ---------- 5. encrypted query latency (log scale) ----------
function encryptedQuery(eq) {
  const rows = eq.rows;
  const width = 1280, height = 520, left = 420, right = 170, top = 120, rowH = 80;
  const lmin = Math.log10(0.1), lmax = Math.log10(Math.max(...rows.map((r) => r.meanLatencyMs)) * 2);
  const sx = (v) => left + (Math.log10(v) - lmin) / (lmax - lmin) * (width - left - right);
  const parts = [];
  for (const tick of [0.1, 1, 10, 100, 1000, 10000].filter((t) => Math.log10(t) <= lmax)) {
    parts.push(`<line x1="${sx(tick)}" y1="${top - 10}" x2="${sx(tick)}" y2="${top + rows.length * rowH}" stroke="${GRID}"/>`);
    parts.push(text(sx(tick), top + rows.length * rowH + 22, `${fmt(tick, tick < 1 ? 1 : 0)} ms`, { size: 12, fill: INK2, anchor: "middle" }));
  }
  rows.forEach((row, r) => {
    const y = top + r * rowH;
    parts.push(text(40, y + 30, `${row.variant} · ${row.label}`, { size: 14, weight: 700 }));
    parts.push(text(40, y + 50, `${row.planStage}; docs examined ${row.docsExamined}`, { size: 12, fill: INK2 }));
    parts.push(hbar(sx(0.1), y + 16, sx(row.meanLatencyMs) - sx(0.1), 34, row.variant === "R" ? SERIES[1] : SERIES[0]));
    parts.push(text(sx(row.meanLatencyMs) + 10, y + 38, `${fmt(row.meanLatencyMs, row.meanLatencyMs < 10 ? 3 : 1)} ms (×${fmt(row.slowdownVsPlaintext, 1)})`, { size: 14, weight: 700 }));
  });
  parts.push(text((left + width - right) / 2, height - 34, "Latency trung bình một lần tra cứu theo citizenId (thang log)", { size: 13, fill: INK2, anchor: "middle" }));
  return page(width, height, "Truy vấn bằng (equality) trên trường được bảo vệ", `${eq.datasetSize.toLocaleString("vi-VN")} document; ${eq.repetitions} lần lặp; cùng server C4 (auth + TLS)`, parts.join("\n"), "benchmark/extension/encrypted-query/encrypted-query.json");
}

// ---------- 6. frequency attack ----------
function frequencyAttack(eq) {
  const groups = [["D", "Deterministic CSFLE"], ["R", "Randomized CSFLE"]];
  const series = [["exactAuxiliary", "Dữ liệu phụ trợ chính xác", SERIES[1]], ["independentAuxiliary", "Dữ liệu phụ trợ độc lập (mẫu khác)", SERIES[0]]];
  const width = 1280, height = 600, left = 90, right = 40, top = 130, bottom = 100;
  const chartH = height - top - bottom;
  const sy = (v) => top + chartH - v / 100 * chartH;
  const groupW = (width - left - right) / groups.length;
  const barW = 150;
  const parts = [legend(left, 104, series.map(([, label, color]) => [label, color]))];
  for (let v = 0; v <= 100; v += 20) {
    parts.push(`<line x1="${left}" y1="${sy(v)}" x2="${width - right}" y2="${sy(v)}" stroke="${GRID}"/>`);
    parts.push(text(left - 10, sy(v) + 4, `${v}%`, { size: 12, fill: INK2, anchor: "end" }));
  }
  const baseline = eq.leakage.D.exactAuxiliary.blindGuessBaselinePercent;
  groups.forEach(([key, label], g) => {
    const cx = left + g * groupW + groupW / 2;
    series.forEach(([skey, , color], i) => {
      const value = eq.leakage[key][skey].recoveryRatePercent;
      const x = cx - barW - 2 + i * (barW + 4);
      parts.push(vbar(x, sy(value), barW, sy(0) - sy(value), color));
      parts.push(text(x + barW / 2, sy(value) - 8, `${fmt(value, 2)}%`, { size: 14, weight: 700, anchor: "middle" }));
    });
    parts.push(text(cx, top + chartH + 26, `${label}`, { size: 15, weight: 700, anchor: "middle" }));
    parts.push(text(cx, top + chartH + 46, `${eq.leakage[key].exactAuxiliary.distinctStoredValues.toLocaleString("vi-VN")} giá trị ciphertext khác nhau cho ${eq.leakage[key].exactAuxiliary.distinctPlaintextValues} mức lương`, { size: 13, fill: INK2, anchor: "middle" }));
  });
  parts.push(`<line x1="${left}" y1="${sy(baseline)}" x2="${width - right}" y2="${sy(baseline)}" stroke="${INK2}" stroke-dasharray="6 4"/>`);
  parts.push(text(width - right, sy(baseline) - 6, `Đoán mù (mức phổ biến nhất) ≈ ${fmt(baseline, 2)}%`, { size: 12, fill: INK2, anchor: "end" }));
  parts.push(`<line x1="${left}" y1="${sy(0)}" x2="${width - right}" y2="${sy(0)}" stroke="${AXIS}"/>`);
  return page(width, height, "Tấn công phân tích tần suất lên trường salary đã mã hóa", "Tỷ lệ bản ghi khôi phục đúng mức lương bằng cách ghép thứ hạng tần suất (Naveed et al., CCS 2015)", parts.join("\n"), "benchmark/extension/encrypted-query/encrypted-query.json");
}

// ---------- 7. storage overhead ----------
function storage(eq) {
  const rows = eq.rows;
  const width = 1280, height = 460, left = 420, right = 220, top = 110, rowH = 70;
  const max = Math.max(...rows.map((r) => r.avgObjSizeBytes)) * 1.05;
  const sx = (v) => left + v / max * (width - left - right);
  const parts = [];
  for (let v = 0; v <= max; v += 100) {
    parts.push(`<line x1="${sx(v)}" y1="${top - 6}" x2="${sx(v)}" y2="${top + rows.length * rowH}" stroke="${GRID}"/>`);
    parts.push(text(sx(v), top + rows.length * rowH + 20, `${v} B`, { size: 12, fill: INK2, anchor: "middle" }));
  }
  rows.forEach((row, r) => {
    const y = top + r * rowH;
    parts.push(text(40, y + 34, `${row.variant} · ${row.label}`, { size: 14, weight: 700 }));
    parts.push(hbar(sx(0), y + 14, sx(row.avgObjSizeBytes) - sx(0), 32, SERIES[0]));
    const delta = row.variant === "P" ? "" : ` (+${fmt(row.dataSizeVsPlaintextPercent, 1)}%)`;
    parts.push(text(sx(row.avgObjSizeBytes) + 10, y + 35, `${row.avgObjSizeBytes} B${delta}`, { size: 14, weight: 700 }));
  });
  parts.push(text((left + width - right) / 2, height - 30, "Kích thước document trung bình (avgObjSize, byte)", { size: 13, fill: INK2, anchor: "middle" }));
  return page(width, height, "Chi phí lưu trữ của mã hóa cấp trường", "Ba trường citizenId, salary, bankAccount; cùng 10.000 document", parts.join("\n"), "benchmark/extension/encrypted-query/encrypted-query.json");
}

// ---------- 8. replica set + QE ----------
function replicaQeLatency(rq) {
  const groups = [
    ["Truy vấn bằng theo citizenId", [["P", rq.equality.P.p50Ms], ["D", rq.equality.D.p50Ms], ["QE", rq.equality.QE.p50Ms]]],
    [`Truy vấn khoảng salary (~${Math.round(rq.range.averageMatchedDocuments)} document)`, [["P", rq.range.P.p50Ms], ["D", null], ["QE", rq.range.QE.p50Ms]]],
    ["Insert một document (w:majority)", [["P", rq.insertLatency.P.p50Ms], ["D", rq.insertLatency.D.p50Ms], ["QE", rq.insertLatency.QE.p50Ms]]]
  ];
  const colors = { P: SERIES[0], D: SERIES[1], QE: SERIES[2] };
  const width = 1280, height = 640, left = 330, right = 190, top = 120, groupH = 150, barH = 30;
  const lmin = Math.log10(0.1), lmax = Math.log10(100);
  const sx = (v) => left + (Math.log10(v) - lmin) / (lmax - lmin) * (width - left - right);
  const parts = [legend(left, 96, [["P – plaintext + index", colors.P], ["D – CSFLE deterministic", colors.D], ["QE – Queryable Encryption", colors.QE]])];
  for (const tick of [0.1, 1, 10, 100]) {
    parts.push(`<line x1="${sx(tick)}" y1="${top}" x2="${sx(tick)}" y2="${top + groups.length * groupH}" stroke="${GRID}"/>`);
    parts.push(text(sx(tick), top + groups.length * groupH + 22, `${fmt(tick, tick < 1 ? 1 : 0)} ms`, { size: 12, fill: INK2, anchor: "middle" }));
  }
  groups.forEach(([label, bars], g) => {
    const y0 = top + g * groupH + 14;
    parts.push(text(40, y0 + 50, label, { size: 14, weight: 700 }));
    bars.forEach(([name, value], i) => {
      const y = y0 + i * (barH + 6);
      if (value === null) {
        parts.push(text(sx(0.1) + 8, y + 21, `${name}: không hỗ trợ trên server (salary randomized)`, { size: 13, fill: INK2 }));
        return;
      }
      parts.push(hbar(sx(0.1), y, sx(value) - sx(0.1), barH, colors[name]));
      const ratio = value / bars[0][1];
      parts.push(text(sx(value) + 8, y + 21, `${name} ${fmt(value, value < 10 ? 2 : 1)} ms${name === "P" ? "" : ` (×${fmt(ratio, 1)})`}`, { size: 13, weight: 700 }));
    });
  });
  parts.push(text((left + width - right) / 2, height - 30, "Latency trung vị p50 (thang log), replica set 3 node, auth + TLS + keyFile", { size: 13, fill: INK2, anchor: "middle" }));
  return page(width, height, "Queryable Encryption trên replica set: chi phí truy vấn và ghi", `${rq.datasetSize.toLocaleString("vi-VN")} document; ${rq.repetitions} lần lặp; contention factor ${rq.contentionFactor}`, parts.join("\n"), "benchmark/extension/replica-qe/replica-qe.json");
}

function replicaQeStorage(rq) {
  const mb = (bytes) => bytes / 1e6;
  const rows = [
    ["P – plaintext", [["Collection", mb(rq.storage.P.dataSizeBytes), SERIES[0]], ["Index", mb(rq.storage.P.totalIndexSizeBytes), SERIES[3]]]],
    ["D – CSFLE deterministic", [["Collection", mb(rq.storage.D.dataSizeBytes), SERIES[0]], ["Index", mb(rq.storage.D.totalIndexSizeBytes), SERIES[3]]]],
    ["QE – Queryable Encryption", [["Collection", mb(rq.storage.QE.dataSizeBytes), SERIES[0]], ["ESC", mb(rq.storage.QE_esc.dataSizeBytes), SERIES[2]], ["ECOC", mb(rq.storage.QE_ecoc.dataSizeBytes), SERIES[4]], ["Index", mb(rq.storage.QE.totalIndexSizeBytes), SERIES[3]]]]
  ];
  const width = 1280, height = 460, left = 330, right = 170, top = 120, rowH = 80;
  const max = Math.max(...rows.map(([, segs]) => segs.reduce((s, [, v]) => s + v, 0))) * 1.05;
  const sx = (v) => left + v / max * (width - left - right);
  const parts = [legend(left, 96, [["Collection chính", SERIES[0]], ["ESC (metadata QE)", SERIES[2]], ["ECOC (metadata QE)", SERIES[4]], ["Index", SERIES[3]]])];
  for (let v = 0; v <= max; v += 10) {
    parts.push(`<line x1="${sx(v)}" y1="${top}" x2="${sx(v)}" y2="${top + rows.length * rowH}" stroke="${GRID}"/>`);
    parts.push(text(sx(v), top + rows.length * rowH + 20, `${v} MB`, { size: 12, fill: INK2, anchor: "middle" }));
  }
  rows.forEach(([label, segs], r) => {
    const y = top + r * rowH + 20;
    parts.push(text(40, y + 22, label, { size: 14, weight: 700 }));
    let x = sx(0);
    segs.forEach(([, value, color], i) => {
      const w = sx(value) - sx(0);
      parts.push(i === segs.length - 1 ? hbar(x, y, w, 34, color) : `<rect x="${x}" y="${y}" width="${Math.max(0, w - 2)}" height="34" fill="${color}"/>`);
      x += w;
    });
    const total = segs.reduce((s, [, v]) => s + v, 0);
    parts.push(text(x + 10, y + 23, `${fmt(total, 1)} MB`, { size: 14, weight: 700 }));
  });
  parts.push(text((left + width - right) / 2, height - 28, "Dung lượng dữ liệu + index cho cùng 10.000 nhân viên", { size: 13, fill: INK2, anchor: "middle" }));
  return page(width, height, "Chi phí lưu trữ của Queryable Encryption", "QE ghi thêm token vào hai collection metadata (ESC, ECOC) và trường __safeContent__ có index", parts.join("\n"), "benchmark/extension/replica-qe/replica-qe.json");
}

export async function generateExtensionCharts() {
  await mkdir(OUT, { recursive: true });
  const attack = await json("benchmark/extension/attack-matrix/attack-matrix.json");
  const stats = await json("benchmark/summary/statistical-tests.json");
  const rcbd = await json("benchmark/extension/rcbd/rcbd-analysis.json");
  const eq = await json("benchmark/extension/encrypted-query/encrypted-query.json");
  if (attack) await save("attack-matrix", attackMatrixChart(attack));
  if (stats) await save("forest-original-layers", forestOriginal(stats));
  if (stats) await save("layer-overhead-original-vs-rcbd", layerComparison(stats, rcbd));
  if (rcbd) await save("rcbd-relative-latency", rcbdRelative(rcbd));
  const rq = await json("benchmark/extension/replica-qe/replica-qe.json");
  if (rq) {
    await save("replica-qe-latency", replicaQeLatency(rq));
    await save("replica-qe-storage", replicaQeStorage(rq));
  }
  if (eq) {
    await save("encrypted-query-latency", encryptedQuery(eq));
    await save("frequency-attack", frequencyAttack(eq));
    await save("encryption-storage", storage(eq));
  }
}

if (path.resolve(process.argv[1] ?? "") === fileURLToPath(import.meta.url)) {
  generateExtensionCharts().catch((error) => {
    console.error(error);
    process.exitCode = 1;
  });
}
