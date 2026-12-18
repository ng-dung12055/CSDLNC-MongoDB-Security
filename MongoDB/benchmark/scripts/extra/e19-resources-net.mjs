/**
 * E19 – tính lại CPU phía server mỗi thao tác sau khi trừ CPU nền (idle.json), không đo thêm.
 * net = (serverCpuMs - idle_ms_per_s(config) * durationMs / 1000) / operations
 * Đọc benchmark/extension/e19/{resources,idle}.json, ghi benchmark/extension/e19/resources-net.json.
 */
import { readFileSync, writeFileSync } from "node:fs";
import path from "node:path";
import { rootDir } from "../../../scripts/lib/config.mjs";
import { percentile, round } from "../lib/statistics.mjs";

const dir = path.join(rootDir, "benchmark", "extension", "e19");
const res = JSON.parse(readFileSync(path.join(dir, "resources.json"), "utf8"));
const idle = JSON.parse(readFileSync(path.join(dir, "idle.json"), "utf8"));
const idleRate = Object.fromEntries(idle.rows.map((r) => [r.config, r.medianIdleCpuMsPerSecond]));
const median = (v) => percentile([...v].sort((a, b) => a - b), 0.5);
const q = (v, p) => percentile([...v].sort((a, b) => a - b), p);
const wids = [...new Set(res.records[0].workloads.map((w) => `${w.workloadId}c${w.concurrency}`))].sort();
const net = (r, w) => (w.serverCpuMs - idleRate[r.config] * w.durationMs / 1000) / w.operations * 1000; // µs/op
const cell = (c, wid) => res.records.filter((r) => r.config === c).map((r) => { const w = r.workloads.find((x) => `${x.workloadId}c${x.concurrency}` === wid); return { block: r.block, net: net(r, w), client: w.clientCpuUsPerOp }; });
const configs = Object.keys(res.table);
const table = Object.fromEntries(configs.map((c) => [c, Object.fromEntries(wids.map((wid) => {
  const v = cell(c, wid).map((x) => x.net);
  return [wid, { netServerCpuUsPerOp: round(median(v), 1), iqr: [round(q(v, 0.25), 1), round(q(v, 0.75), 1)] }];
}))]));
const pairs = [["C1", "C0"], ["C2", "C1"], ["C3", "C2"], ["C4", "C3"], ["C5", "C4"], ["C4", "C0"]];
const comparisons = pairs.map(([t, b]) => {
  const per = wids.map((wid) => {
    const T = cell(t, wid), B = cell(b, wid);
    const diffs = T.map((x) => x.net - B.find((y) => y.block === x.block).net);
    const clientDiffs = T.map((x) => x.client - B.find((y) => y.block === x.block).client);
    return { workload: wid, netServerDiffUsPerOp: round(median(diffs), 1), positiveBlocks: diffs.filter((d) => d > 0).length, clientDiffUsPerOp: round(median(clientDiffs), 1) };
  });
  return { comparison: `${t}/${b}`, perWorkload: per, layerMedianNetServerDiffUsPerOp: round(median(per.map((x) => x.netServerDiffUsPerOp)), 1), layerMedianClientDiffUsPerOp: round(median(per.map((x) => x.clientDiffUsPerOp)), 1) };
});
const memory = Object.fromEntries(configs.map((c) => [c, { peakMiB: res.table[c].memoryPeakMiB, endMiB: res.table[c].memoryEndMiB }]));
const out = { evidence: "E19", part: "resources-net", generatedAt: new Date().toISOString(), idleCpuMsPerSecond: idleRate, blocks: res.blocks, table, comparisons, memory,
  notes: ["Hiệu theo khối, đơn vị µs CPU mỗi thao tác; positiveBlocks là số khối (trên 10) có hiệu dương.", "CPU nền đo riêng một lần cho mỗi cấu hình (idle.json), dao động khoảng ±50 ms/s giữa các cửa sổ 10 s; với lượt 2 s, sai số tương ứng khoảng ±0,1 ms CPU mỗi thao tác."] };
writeFileSync(path.join(dir, "resources-net.json"), `${JSON.stringify(out, null, 2)}\n`);
for (const c of comparisons) console.log(c.comparison, "server", c.layerMedianNetServerDiffUsPerOp, "client", c.layerMedianClientDiffUsPerOp, c.perWorkload.map((x) => `${x.workload}:${x.netServerDiffUsPerOp}(${x.positiveBlocks}/10)|cl${x.clientDiffUsPerOp}`).join(" "));
for (const c of configs) console.log(c, wids.map((w) => `${w}:${table[c][w].netServerCpuUsPerOp}`).join(" "), memory[c]);
