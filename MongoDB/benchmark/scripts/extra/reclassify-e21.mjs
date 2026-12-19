// E21-R: re-reads the recorded SEC and attack-matrix results (E1-SEC', E7, E9, E3, E11) and checks, from
// the stored error messages and the mongod logs saved with each run, whether every PASS / BLOCKED came
// from the expected refusal and not from an environment error. Read-only on the inputs; no new measurement.
// The rules mirror scripts/security/lib/outcome-classifier.mjs, but match messages because the recorded
// files did not keep error codes.
//
// Run from MongoDB/:  node benchmark/scripts/extra/reclassify-e21.mjs
import { existsSync } from "node:fs";
import { mkdir, readFile, writeFile } from "node:fs/promises";
import path from "node:path";
import { rootDir } from "../../../scripts/lib/config.mjs";

const B = path.join(rootDir, "benchmark");
const OUT = path.join(B, "extension", "e21");

const SEC_RUNS = [
  { code: "E1-SEC'", file: "summary/security-test-results.json", log: "evidence/C4/security/mongodb-system.log" },
  { code: "E7", file: "extension/_archive/2026-12-17-truoc-sua-hr_staff/security/security-test-results-C5.json", log: "extension/_archive/2026-12-17-truoc-sua-hr_staff/security/C5/mongodb-system.log" },
  { code: "E9", file: "extension/security/security-test-results-C5.json", log: "extension/security/C5/mongodb-system.log" }
];
const MATRIX_RUNS = [
  { code: "E3", file: "extension/attack-matrix/attack-matrix.json" },
  { code: "E11", file: "extension/attack-matrix-c5-sau-sua/attack-matrix.json" }
];

// Denial tests: the stored message must show the expected refusal.
const SEC_RULES = {
  SEC01: { rx: /requires authentication/i, layer: "Authentication (code 13)" },
  SEC02: { rx: /^Authentication failed/i, layer: "Authentication (code 18)" },
  SEC05: { rx: /not authorized on secure_hr_db to execute command \{ find: "salaries"/, layer: "RBAC (code 13)" },
  SEC06: { rx: /not authorized on secure_hr_db to execute command \{ insert: "employees"/, layer: "RBAC (code 13)" },
  SEC07: { rx: /not authorized on secure_hr_db to execute command \{ update: "employees"/, layer: "RBAC (code 13)" },
  SEC08: { rx: /not authorized on secure_hr_db to execute command \{ delete: "employees"/, layer: "RBAC (code 13)" },
  SEC09: { rx: /not authorized on secure_hr_db to execute command \{ dropDatabase: 1/, layer: "RBAC (code 13)" },
  SEC10: { rx: /connection .* closed/i, layer: "requireTLS", needsLog: /SSLHandshakeFailed/ },
  SEC16: { rx: /not authorized on secure_hr_db to execute command \{ find: "employees"/, layer: "RBAC (code 13)" },
  SEC18: { rx: /not authorized on secure_hr_db to execute command \{ find: "employees"/, layer: "RBAC (code 13)" },
  SEC19: { rx: /globalScriptEngine/, layer: "security.javascriptEnabled=false" },
  SEC20: { rx: /Document failed validation/, layer: "$jsonSchema (code 121)" }
};

const MATRIX_RULES = {
  A1: (r) => /requires authentication/i.test(r.detail),
  A2: (r) => /salaries: not authorized/.test(r.detail) && /drop: not authorized/.test(r.detail),
  A3: (r, config) => (config === "C5"
    ? /find trên employees bị từ chối; view chỉ trả về/.test(r.detail)
    : /not authorized on encryption to execute command \{ find: "__keyVault"/.test(r.detail)),
  A4: (r) => r.evidence?.readSucceeded === true && r.evidence?.tlsHandshakeObserved === true,
  A5: (r) => /root chỉ thấy BSON Binary subtype 6/.test(r.detail),
  A6: (r) => ["citizenId", "salary", "bankAccount"].every((f) => String(r.evidence?.[f]).startsWith("binary-subtype-6")),
  A7: (r) => /globalScriptEngine/.test(r.detail),
  A8: (r) => /Operator or dotted key/.test(r.detail) && r.evidence?.legitimateLookupStillWorks === true,
  A9: (r) => /Document failed validation/.test(r.detail)
};

const readJson = async (relative) => JSON.parse(await readFile(path.join(B, relative), "utf8"));

const secOut = [];
for (const run of SEC_RUNS) {
  const data = await readJson(run.file);
  const logPath = path.join(B, run.log);
  const log = existsSync(logPath) ? await readFile(logPath, "utf8") : "";
  const logCounts = {
    authorizationFailedCode13: (log.match(/"Checking authorization failed","attr":\{"error":\{"code":13/g) ?? []).length,
    sslHandshakeFailedCode141: (log.match(/"code":141,"codeName":"SSLHandshakeFailed"/g) ?? []).length,
    authenticationFailed: (log.match(/"msg":"Authentication failed"/g) ?? []).length
  };
  const tests = data.results.map((r) => {
    const rule = SEC_RULES[r.testId];
    if (!rule) return { testId: r.testId, recorded: r.status, kind: "positive", reclassified: r.status, basis: "Ca dương tính: chỉ PASS khi thao tác thành công và kết quả đúng; không bị ảnh hưởng bởi lỗi chấm điểm." };
    const msgOk = rule.rx.test(r.message);
    const logOk = rule.needsLog ? rule.needsLog.test(log) : true;
    const confirmed = r.status === "PASS" && msgOk && logOk;
    return {
      testId: r.testId,
      recorded: r.status,
      kind: "denial",
      reclassified: confirmed ? "PASS" : "ERROR",
      basis: `${rule.layer}; thông báo lưu: "${r.message.slice(0, 90)}"${rule.needsLog ? `; log mongod có SSLHandshakeFailed: ${logOk}` : ""}`
    };
  });
  secOut.push({
    code: run.code, file: `benchmark/${run.file}`, log: existsSync(logPath) ? `benchmark/${run.log}` : null, generatedAt: data.generatedAt, config: data.config,
    logCounts,
    recordedPass: tests.filter((t) => t.recorded === "PASS").length,
    confirmedPass: tests.filter((t) => t.reclassified === "PASS").length,
    total: tests.length,
    tests
  });
}

const matrixOut = [];
for (const run of MATRIX_RUNS) {
  const data = await readJson(run.file);
  const cells = [];
  for (const [config, attacks] of Object.entries(data.matrix)) {
    for (const [id, r] of Object.entries(attacks)) {
      if (r.outcome !== "BLOCKED") { cells.push({ config, id, recorded: r.outcome, reclassified: r.outcome }); continue; }
      const ok = MATRIX_RULES[id](r, config);
      cells.push({ config, id, recorded: "BLOCKED", reclassified: ok ? "BLOCKED" : "ERROR", detail: String(r.detail).slice(0, 120) });
    }
  }
  matrixOut.push({
    code: run.code, file: `benchmark/${run.file}`, startedAt: data.startedAt,
    recordedBlocked: cells.filter((c) => c.recorded === "BLOCKED").length,
    confirmedBlocked: cells.filter((c) => c.reclassified === "BLOCKED").length,
    note: "A3 trên C5: tệp không lưu lỗi của lệnh find trên employees; cùng client đọc được view ngay sau đó (không phải lỗi kết nối), và SEC16 của lượt SEC tương ứng ghi code 13.",
    cells
  });
}

await mkdir(OUT, { recursive: true });
const report = {
  experiment: "E21-R (phân tích lại kết quả đã lưu, không đo thêm)",
  generatedAt: new Date().toISOString(),
  sec: secOut,
  attackMatrix: matrixOut
};
await writeFile(path.join(OUT, "reclassify-recorded.json"), `${JSON.stringify(report, null, 2)}\n`, "utf8");
for (const s of secOut) console.log(`${s.code} ${s.config}: recorded PASS ${s.recordedPass}/${s.total}, confirmed ${s.confirmedPass}/${s.total}; log code13=${s.logCounts.authorizationFailedCode13}, SSLHandshakeFailed=${s.logCounts.sslHandshakeFailedCode141}`);
for (const m of matrixOut) console.log(`${m.code}: recorded BLOCKED ${m.recordedBlocked}, confirmed ${m.confirmedBlocked}`);
