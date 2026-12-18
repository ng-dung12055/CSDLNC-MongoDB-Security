/** Writes docs/EXTENSION_RESULTS.md from the extension JSON files (no hand-typed numbers). */
import { readFile, writeFile } from "node:fs/promises";
import path from "node:path";
import { rootDir } from "./lib/config.mjs";

const load = async (relative) => JSON.parse(await readFile(path.join(rootDir, relative), "utf8"));
const f = (value, digits = 2) => (value === null || value === undefined ? "—" : Number(value).toFixed(digits));

const stats = await load("benchmark/summary/statistical-tests.json");
const rcbd = await load("benchmark/extension/rcbd/rcbd-analysis.json");
const attackMd = await readFile(path.join(rootDir, "benchmark/extension/attack-matrix/attack-matrix.md"), "utf8");
const eq = await load("benchmark/extension/encrypted-query/encrypted-query.json");
const km = await load("benchmark/extension/key-management/key-management.json");
const sec5 = await load("benchmark/extension/security/security-test-results-C5.json");

const lines = [];
lines.push("# Kết quả đánh giá mở rộng (v2.0)", "", "Sinh tự động bởi `node scripts/write-extension-results.mjs` từ các file JSON trong `benchmark/`.", "");
lines.push("## E0 – Thống kê suy luận trên 800 raw run gốc", "", "| Lớp | Δ latency trung vị | CI95 bootstrap | Tổ hợp tăng | Wilcoxon p | Có ý nghĩa sau Holm | MDE trung vị |", "|---|---:|---|---:|---:|---:|---:|");
for (const l of stats.layerSummary) lines.push(`| ${l.comparison} ${l.layer} | ${f(l.medianLatencyChangePercent)}% | ${l.medianLatencyChangeBootstrapCi95} | ${l.positiveChanges} | ${l.wilcoxonSignedRankP} | ${l.significantOverhead}/16 | ${f(l.medianMinimumDetectableEffectPercent, 1)}% |`);
lines.push("", `Có ý nghĩa sau Holm (64 phép): ${stats.tests.filter((t) => t.significantAt05).map((t) => `${t.comparison} ${t.workloadId}`).join(", ")}.`, "");
lines.push("## E1 – Ma trận tấn công", "", attackMd);
lines.push(`## E1b – SEC01–SEC22 trên C5: ${sec5.results.filter((r) => r.status === "PASS").length}/${sec5.results.length} PASS`, "");
lines.push("## E2 – Tái lập RCBD (p50, Wilcoxon, Holm)", "", `${rcbd.design.blocks} khối × ${rcbd.design.configs.length} cấu hình; ${rcbd.integrity.records} lần dựng; ${rcbd.integrity.operationErrors} lỗi; ${rcbd.integrity.interference.length} lần đo bị nhiễu host (giữ lại).`, "",
  "| Lớp | Δ p50 trung vị | CI95 bootstrap | Workload tăng | Có ý nghĩa | Δ theo trung bình (độ nhạy) |", "|---|---:|---|---:|---:|---:|");
for (const l of rcbd.layerSummary) lines.push(`| ${l.comparison} ${l.layer} | ${f(l.medianLatencyChangePercent)}% | ${l.bootstrapCi95} | ${l.workloadsWithIncrease} | ${l.significantOverhead}/${l.workloads} | ${f(l.sensitivityMedianMeanChangePercent)}% |`);
lines.push("", "## E3 – Truy vấn trên trường mã hóa", "", "| Phương án | Latency TB (ms) | P95 (ms) | ×P | Plan | avgObjSize (B) | Dữ liệu vs P |", "|---|---:|---:|---:|---|---:|---:|");
for (const r of eq.rows) lines.push(`| ${r.variant} – ${r.label} | ${f(r.meanLatencyMs, 3)} | ${f(r.p95LatencyMs, 3)} | ${f(r.slowdownVsPlaintext)} | ${r.planStage} | ${r.avgObjSizeBytes} | ${f(r.dataSizeVsPlaintextPercent, 1)}% |`);
lines.push("", "Tấn công tần suất trên salary:", "", "| Phương án | Ciphertext khác nhau | Khôi phục (phụ trợ chính xác) | Khôi phục (phụ trợ độc lập) | Đoán mù |", "|---|---:|---:|---:|---:|");
for (const key of ["D", "R"]) {
  const l = eq.leakage[key];
  lines.push(`| ${key} | ${l.exactAuxiliary.distinctStoredValues} | ${l.exactAuxiliary.recoveryRatePercent}% | ${l.independentAuxiliary.recoveryRatePercent}% | ${l.exactAuxiliary.blindGuessBaselinePercent}% |`);
}
lines.push("", "## E4 – Quản lý khóa", "",
  `- K1 rewrapManyDataKey: ${km.K1.rewrappedKeys}/${km.K1.deks} DEK trong ${km.K1.rewrapDurationMs} ms; ciphertext collection giữ nguyên: ${km.K1.collectionCiphertextByteIdentical}; CMK mới giải mã ${km.K1.decryptWithNewCmkOnly.decrypted}/${km.K1.decryptWithNewCmkOnly.total}, CMK cũ ${km.K1.decryptWithOldCmkOnly.decrypted}/${km.K1.decryptWithOldCmkOnly.total}.`,
  `- K2 crypto-shredding: sau khi xoá DEK của ${km.K2.victim}, client mới đọc được ${km.K2.afterShreddingFreshClient.readable}/${km.K2.subjects}, không giải mã được ${km.K2.afterShreddingFreshClient.unreadable}.`,
  `- K3: instance đã nạp DEK vẫn giải mã ngay sau khi xoá: ${km.K3.sameInstanceDecryptRightAfterDelete} (cache DEK của libmongocrypt).`, "");
const rq = await load("benchmark/extension/replica-qe/replica-qe.json");
lines.push("## E5 – Replica set (keyFile + TLS) và Queryable Encryption", "", `Kiểm thử RS01–RS07: ${rq.security.filter((r) => r.status === "PASS").length}/${rq.security.length} PASS.`, "",
  "| Chỉ số (p50) | P | D | QE |", "|---|---:|---:|---:|",
  `| Nạp 10.000 doc (doc/s) | ${f(rq.seed.P.docsPerSecond, 0)} | ${f(rq.seed.D.docsPerSecond, 0)} | ${f(rq.seed.QE.docsPerSecond, 0)} |`,
  `| Insert w:majority (ms) | ${f(rq.insertLatency.P.p50Ms)} | ${f(rq.insertLatency.D.p50Ms)} | ${f(rq.insertLatency.QE.p50Ms)} |`,
  `| Truy vấn bằng (ms) | ${f(rq.equality.P.p50Ms, 3)} | ${f(rq.equality.D.p50Ms, 3)} | ${f(rq.equality.QE.p50Ms, 3)} |`,
  `| Truy vấn khoảng (ms) | ${f(rq.range.P.p50Ms)} | — | ${f(rq.range.QE.p50Ms)} |`,
  `| Dữ liệu + metadata (MB) | ${f(rq.storage.P.dataSizeBytes / 1e6, 1)} | ${f(rq.storage.D.dataSizeBytes / 1e6, 1)} | ${f(rq.storage.QE_total.dataSizeBytes / 1e6, 1)} |`,
  `| Khôi phục salary (tần suất) | — | — | ${rq.leakage.salaryFrequencyAttackExactAux.recoveryRatePercent}% |`, "",
  `Write concern: w:1 p50 ${f(rq.writeConcern.w1.p50Ms)} ms, w:majority p50 ${f(rq.writeConcern.majority.p50Ms)} ms.`, "");
await writeFile(path.join(rootDir, "docs", "EXTENSION_RESULTS.md"), `${lines.join("\n")}\n`, "utf8");
console.log("wrote docs/EXTENSION_RESULTS.md");
