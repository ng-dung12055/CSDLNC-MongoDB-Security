/**
 * Cỡ hiệu ứng vững cho các so sánh C4/C3 có ý nghĩa trong RCBD (Bảng 5.8), tính lại trên extension/rcbd/raw/ (E2), không đo thêm.
 *   ln ratio theo khối: l_b = ln(p50(C4, b) / p50(C3, b)), p50 tính như analyze-randomized-blocks.mjs
 *   d       = mean(l) / sd(l)                 (đúng cột "Cỡ hiệu ứng" của Bảng 5.8)
 *   d_robust = median(l) / (1.4826 * MAD(l))  (MAD = trung vị |l_b - median(l)|)
 *   d_excl17 = d khi bỏ riêng khối 17 (khối có lần đo nhiễu C3/W1c1 trong integrity.interference)
 * Chạy: node benchmark/scripts/extra/rcbd-robust-effect-size.mjs   (trong thư mục MongoDB)
 * Ghi: benchmark/extension/reanalysis/rcbd-robust-effect-size.json
 */
import { readFile, writeFile } from "node:fs/promises";
import path from "node:path";
import { fileURLToPath } from "node:url";
import { percentile } from "../lib/statistics.mjs";

const here = path.dirname(fileURLToPath(import.meta.url));
const bench = path.resolve(here, "../..");
const raw = path.join(bench, "extension/rcbd/raw");
const out = path.join(bench, "extension/reanalysis/rcbd-robust-effect-size.json");

const median = (v) => { const s = [...v].sort((a, b) => a - b); const n = s.length; return n % 2 ? s[(n - 1) / 2] : (s[n / 2 - 1] + s[n / 2]) / 2; };
const mean = (v) => v.reduce((a, b) => a + b, 0) / v.length;
const sd = (v) => { const m = mean(v); return Math.sqrt(v.reduce((a, b) => a + (b - m) ** 2, 0) / (v.length - 1)); };
const r3 = (x) => Math.round(x * 1000) / 1000;

async function p50(block, config, workloadId, concurrency) {
  const file = path.join(raw, `B${String(block).padStart(2, "0")}-${config}.json`);
  const run = JSON.parse(await readFile(file, "utf8"));
  const w = run.workloads.find((x) => x.workloadId === workloadId && x.concurrency === concurrency);
  return percentile([...w.latenciesMs].sort((a, b) => a - b), 0.5);
}

const blocks = Array.from({ length: 20 }, (_, i) => i + 1);
const rows = [];
for (const workloadId of ["W1", "W5", "W7", "W10"]) {
  const l = [];
  for (const b of blocks) l.push(Math.log((await p50(b, "C4", workloadId, 1)) / (await p50(b, "C3", workloadId, 1))));
  const med = median(l);
  const mad = median(l.map((x) => Math.abs(x - med)));
  const excl = l.filter((_, i) => blocks[i] !== 17);
  rows.push({
    comparison: "C4/C3", workload: `${workloadId}c1`, blocks: l.length,
    d: r3(mean(l) / sd(l)), dRobust: Math.round((med / (1.4826 * mad)) * 100) / 100,
    medianLnRatio: r3(med), madLnRatio: r3(mad), dExcludingBlock17: r3(mean(excl) / sd(excl)),
    block17LnRatio: r3(l[16])
  });
}
const result = {
  generatedAt: new Date().toISOString(),
  source: "extension/rcbd/raw (E2, 26/11/2026); reanalysis only, no new measurement",
  definitions: {
    d: "mean(ln ratio) / sd(ln ratio) over 20 blocks (same as effectSizeLogRatio in rcbd-analysis.json)",
    dRobust: "median(ln ratio) / (1.4826 * MAD(ln ratio))",
    dExcludingBlock17: "d with block 17 removed (interference run C3/W1c1, p50 2.1978 ms, factor 4.75)"
  },
  rows
};
await writeFile(out, JSON.stringify(result, null, 2) + "\n", "utf8");
console.table(rows);
console.log("ghi", path.relative(bench, out));
