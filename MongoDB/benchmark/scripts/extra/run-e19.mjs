/**
 * E19 (18/12/2026) – các phép đo bổ sung theo bản nhận xét kiểu giảng viên.
 * Không sửa script gốc; dùng lại lab, dataset và workload của RCBD.
 *
 *   view-guard  C5: chi phí đọc qua view employees_directory và chi phí Input Guard (safeEmployeeLookup)
 *   resources   RCBD thu nhỏ C0–C5 có đọc bộ đếm cgroup v2 (cpu.stat, memory.current, memory.peak)
 *   noise       W8/W9 c=10 (và W3 c=1 làm đối chứng) với giới hạn 2 CPU so với 4 CPU, kèm throttling và độ trễ event loop phía client
 *   order-e4    chạy lại phần tra cứu của E4 (P, D, H, R) theo thứ tự ngẫu nhiên, bằng tài khoản chỉ có quyền find
 *   order-e6    chạy lại insert và truy vấn bằng của E6 (P, D, QE) theo thứ tự ngẫu nhiên, bằng tài khoản app (qe_application)
 *
 * Chạy: node benchmark/scripts/extra/run-e19.mjs <phần>     Kết quả: benchmark/extension/e19/<phần>.json
 * Mật khẩu tạm của tài khoản đo ở order-e4 sinh ngẫu nhiên trong bộ nhớ, không ghi ra đĩa.
 */
import { execFileSync } from "node:child_process";
import { createHmac, randomBytes } from "node:crypto";
import { mkdir, writeFile } from "node:fs/promises";
import os from "node:os";
import path from "node:path";
import { monitorEventLoopDelay } from "node:perf_hooks";
import { ClientEncryption, Long, MongoClient } from "mongodb";
import { ALL_CONFIGS, connectionSettings, containerName, rootDir, usesEncryption } from "../../../scripts/lib/config.mjs";
import { createClientEncryption, ensureDataKey, getDataKeyId, loadLocalMasterKey } from "../../../scripts/lib/encryption.mjs";
import { createEmployee, employeeCode, mulberry32 } from "../../../scripts/lib/dataset.mjs";
import { safeEmployeeLookup, assertNoOperatorKeys, requireString } from "../../../scripts/lib/input-guard.mjs";
import { startConfig, stopAll, stopConfig } from "../../../scripts/lab.mjs";
import { rsSettings, startReplicaSet, stopReplicaSet } from "../../../scripts/rs-lab.mjs";
import { DIRECTORY_FIELDS, seedDatabase } from "../../../scripts/seed/seed.mjs";
import { executeWorkload } from "../lib/workloads.mjs";
import { RCBD_WORKLOADS } from "../run-randomized-blocks.mjs";
import { mean, percentile, round } from "../lib/statistics.mjs";

const OUT = path.join(rootDir, "benchmark", "extension", "e19");
const SEED = 20261219;

function shuffle(items, seed) {
  const out = [...items];
  const random = mulberry32(seed >>> 0);
  for (let i = out.length - 1; i > 0; i -= 1) {
    const j = Math.floor(random() * (i + 1));
    [out[i], out[j]] = [out[j], out[i]];
  }
  return out;
}
const stats = (samples) => {
  const s = [...samples].sort((a, b) => a - b);
  return { n: s.length, meanMs: round(mean(s), 4), p50Ms: round(percentile(s, 0.5), 4), p95Ms: round(percentile(s, 0.95), 4), p99Ms: round(percentile(s, 0.99), 4), maxMs: round(s[s.length - 1], 4) };
};
const median = (v) => percentile([...v].sort((a, b) => a - b), 0.5);
function environment() {
  const docker = execFileSync("docker", ["info", "--format", "{{.ServerVersion}}|{{.NCPU}}|{{.MemTotal}}|{{.KernelVersion}}"], { encoding: "utf8" }).trim().split("|");
  return {
    cpuModel: os.cpus()[0]?.model?.trim(), logicalCpus: os.cpus().length, hostMemoryBytes: os.totalmem(),
    platform: `${os.type()} ${os.release()}`, node: process.version,
    docker: { serverVersion: docker[0], vmCpus: Number(docker[1]), vmMemoryBytes: Number(docker[2]), kernel: docker[3] }
  };
}
async function save(name, data) {
  await mkdir(OUT, { recursive: true });
  const file = path.join(OUT, `${name}.json`);
  await writeFile(file, `${JSON.stringify({ evidence: "E19", part: name, generatedAt: new Date().toISOString(), environment: environment(), ...data }, null, 2)}\n`, "utf8");
  console.log("ghi", file);
}

/** Bộ đếm cgroup v2 của container, đọc bằng docker exec (tiến trình cat chạy trong cùng cgroup). */
function readCgroup(container) {
  const text = execFileSync("docker", ["exec", container, "sh", "-c",
    "cat /sys/fs/cgroup/cpu.stat; echo memory.current $(cat /sys/fs/cgroup/memory.current); echo memory.peak $(cat /sys/fs/cgroup/memory.peak 2>/dev/null || echo -1); echo cpu.max $(cat /sys/fs/cgroup/cpu.max)"], { encoding: "utf8" });
  const out = {};
  for (const line of text.trim().split(/\r?\n/)) {
    const [k, ...v] = line.trim().split(/\s+/);
    out[k] = k === "cpu.max" ? v.join(" ") : Number(v[0]);
  }
  return out;
}
const cgDelta = (a, b) => ({
  cpuMs: (b.usage_usec - a.usage_usec) / 1000, userMs: (b.user_usec - a.user_usec) / 1000, systemMs: (b.system_usec - a.system_usec) / 1000,
  nrPeriods: b.nr_periods - a.nr_periods, nrThrottled: b.nr_throttled - a.nr_throttled, throttledMs: (b.throttled_usec - a.throttled_usec) / 1000
});
function cgOverhead(container) {
  const r = [readCgroup(container), readCgroup(container), readCgroup(container), readCgroup(container), readCgroup(container)];
  return round(median(r.slice(1).map((x, i) => (x.usage_usec - r[i].usage_usec) / 1000)), 3);
}

async function timed(count, op, concurrency = 1) {
  const samples = new Array(count); let next = 0; let errors = 0;
  const started = performance.now();
  await Promise.all(Array.from({ length: concurrency }, async () => {
    for (;;) {
      const i = next++; if (i >= count) return;
      const t = performance.now();
      try { await op(i); } catch { errors += 1; } finally { samples[i] = performance.now() - t; }
    }
  }));
  return { samples, errors, durationMs: performance.now() - started };
}

// ------------------------------------------------------------------ view-guard
async function viewGuard() {
  const ROUNDS = 20, OPS = 1000, WARM = 200;
  startConfig("C5", { fresh: true });
  const dataset = await seedDatabase("C5", { outputDir: path.join(OUT, "datasets") });
  const app = new MongoClient(connectionSettings("C5", "app").uri, connectionSettings("C5", "app").options);
  const staff = new MongoClient(connectionSettings("C5", "hr_staff").uri, connectionSettings("C5", "hr_staff").options);
  try {
    await app.connect(); await staff.connect();
    const emp = app.db("secure_hr_db").collection("employees");
    const dir = staff.db("secure_hr_db").collection("employees_directory");
    const projection = Object.fromEntries(DIRECTORY_FIELDS.map((f) => [f, 1]));
    const pairs = await emp.find({}, { projection: { employeeCode: 1, email: 1 } }).toArray();
    const byCode = new Map(pairs.map((d) => [d.employeeCode, d.email]));
    const N = dataset.employeeCount;
    const codeAt = (r) => employeeCode(1 + Math.floor(r() * N));
    const variants = {
      V0_collection_app: async (r) => { if (!(await emp.findOne({ employeeCode: codeAt(r) }, { projection }))) throw new Error("miss"); },
      V1_view_hr_staff: async (r) => { if (!(await dir.findOne({ employeeCode: codeAt(r) }))) throw new Error("miss"); },
      G0_unguarded_app: async (r) => { const c = codeAt(r); if (!(await emp.findOne({ employeeCode: c, email: byCode.get(c) }, { projection: { employeeCode: 1 } }))) throw new Error("miss"); },
      G1_safeEmployeeLookup_app: async (r) => { const c = codeAt(r); if (!(await safeEmployeeLookup(emp, { code: c, email: byCode.get(c) }))) throw new Error("miss"); }
    };
    const plans = {
      V0Raw: await emp.find({ employeeCode: employeeCode(1) }, { projection }).explain("executionStats"),
      V1: (await dir.find({ employeeCode: employeeCode(1) }).explain("executionStats"))
    };
    const planSummary = {
      V0: { stage: [...new Set(JSON.stringify(plans.V0Raw).match(/IXSCAN|COLLSCAN/g) ?? [])], totalKeysExamined: plans.V0Raw.executionStats.totalKeysExamined, totalDocsExamined: plans.V0Raw.executionStats.totalDocsExamined },
      V1: [...new Set(JSON.stringify(plans.V1).match(/IXSCAN|COLLSCAN/g) ?? [])], V1totalKeysExamined: JSON.stringify(plans.V1).match(/"totalKeysExamined":(\d+)/)?.[1] ?? null
    };
    const raw = Object.fromEntries(Object.keys(variants).map((k) => [k, []]));
    const order = [];
    for (let round_ = 1; round_ <= ROUNDS; round_ += 1) {
      const names = shuffle(Object.keys(variants), SEED + round_ * 7919); order.push(names);
      for (const name of names) {
        const r = mulberry32(SEED + round_ * 31);
        for (let i = 0; i < WARM; i += 1) await variants[name](r);
        const rr = mulberry32(SEED + round_ * 131);
        const { samples, errors } = await timed(OPS, () => variants[name](rr));
        if (errors) throw new Error(`${name} errors ${errors}`);
        raw[name].push(stats(samples));
      }
      console.log("round", round_, Object.fromEntries(Object.entries(raw).map(([k, v]) => [k, v.at(-1).p50Ms])));
    }
    // vi mô: riêng hàm kiểm đầu vào, không gọi server
    const micro = [];
    const body = { code: employeeCode(4242), email: byCode.get(employeeCode(4242)) };
    for (let rep = 0; rep < 20; rep += 1) {
      const n = 200_000; const t = performance.now();
      for (let i = 0; i < n; i += 1) { assertNoOperatorKeys(body, "body"); requireString(body.code, "code", { maxLength: 80, pattern: /^[A-Z0-9-]{3,80}$/ }); requireString(body.email, "email", { maxLength: 254, pattern: /^[^@\s]+@[^@\s]+$/ }); }
      micro.push(((performance.now() - t) * 1000) / n);
    }
    const perRoundRatio = (a, b) => raw[a].map((x, i) => 100 * (x.p50Ms / raw[b][i].p50Ms - 1));
    const summary = {
      p50MedianMs: Object.fromEntries(Object.entries(raw).map(([k, v]) => [k, round(median(v.map((x) => x.p50Ms)), 4)])),
      viewVsCollectionPercent: { median: round(median(perRoundRatio("V1_view_hr_staff", "V0_collection_app")), 2), perRound: perRoundRatio("V1_view_hr_staff", "V0_collection_app").map((x) => round(x, 2)) },
      guardVsUnguardedPercent: { median: round(median(perRoundRatio("G1_safeEmployeeLookup_app", "G0_unguarded_app")), 2), perRound: perRoundRatio("G1_safeEmployeeLookup_app", "G0_unguarded_app").map((x) => round(x, 2)) },
      guardOnlyMicroseconds: { median: round(median(micro), 3), min: round(Math.min(...micro), 3), max: round(Math.max(...micro), 3), callsPerRep: 200_000, reps: 20 }
    };
    console.log(JSON.stringify(summary, null, 1));
    await save("view-guard", { config: "C5", rounds: ROUNDS, operations: OPS, warmup: WARM, seed: SEED, datasetSha256: dataset.logicalDatasetSha256,
      notes: ["V0: tài khoản app đọc employees với projection đúng bằng các trường của view; V1: hr_staff đọc view employees_directory. Hai tài khoản khác nhau nên chênh lệch gồm cả khác biệt tài khoản.",
        "G0 và G1 cùng tài khoản app, cùng filter {employeeCode, email}; G1 gọi safeEmployeeLookup (assertNoOperatorKeys + requireString) trước khi truy vấn."],
      order, planSummary, summary, raw });
  } finally {
    await app.close(); await staff.close(); stopConfig("C5", { volumes: true });
  }
}

// ------------------------------------------------------------------ resources
async function resources() {
  const BLOCKS = Number(process.env.E19_BLOCKS ?? 10), OPS = 1000, AGG = 20, WARM = 200;
  const records = []; const design = [];
  for (let block = 1; block <= BLOCKS; block += 1) {
    const configOrder = shuffle(ALL_CONFIGS, SEED + block * 7919);
    const workloadOrder = shuffle(RCBD_WORKLOADS, SEED + block * 104729);
    design.push({ block, configOrder, workloadOrder: workloadOrder.map((w) => `${w.workloadId}c${w.concurrency}`) });
    for (const config of configOrder) {
      startConfig(config, { fresh: true });
      const container = containerName(config);
      const afterStart = readCgroup(container);
      const dataset = await seedDatabase(config, { outputDir: path.join(OUT, "datasets") });
      const afterSeed = readCgroup(container);
      const overheadMs = cgOverhead(container);
      const settings = connectionSettings(config, "app", { maxPoolSize: 20 });
      const client = new MongoClient(settings.uri, settings.options);
      try {
        await client.connect();
        const database = client.db("secure_hr_db");
        const encryption = usesEncryption(config) ? { clientEncryption: createClientEncryption(client), keyId: await getDataKeyId(client) } : undefined;
        const context = { config, database, datasetSize: dataset.employeeCount, encryption };
        for (const spec of workloadOrder) await executeWorkload(spec, context, { operations: WARM, aggregationOperations: 3, repetition: 0, warmup: true });
        const workloads = [];
        for (const spec of workloadOrder) {
          const before = readCgroup(container); const clientBefore = process.cpuUsage();
          const result = await executeWorkload(spec, context, { operations: OPS, aggregationOperations: AGG, repetition: 100 + block, warmup: false });
          const clientCpu = process.cpuUsage(clientBefore); const after = readCgroup(container);
          const d = cgDelta(before, after); const n = result.latenciesMs.length;
          workloads.push({ workloadId: spec.workloadId, concurrency: spec.concurrency, operations: n, errors: result.errors.length, durationMs: round(result.totalDurationMs, 2),
            p50Ms: round(median(result.latenciesMs), 4), serverCpuMs: round(d.cpuMs - overheadMs, 3), serverCpuUsPerOp: round(1000 * (d.cpuMs - overheadMs) / n, 2),
            clientCpuUsPerOp: round((clientCpu.user + clientCpu.system) / n, 2), nrThrottled: d.nrThrottled, throttledMs: round(d.throttledMs, 2), memoryCurrentBytes: after["memory.current"] });
        }
        const end = readCgroup(container);
        records.push({ block, config, datasetSha256: dataset.logicalDatasetSha256, cpuMax: end["cpu.max"], cgroupReadOverheadMs: overheadMs,
          memory: { afterStartBytes: afterStart["memory.current"], afterSeedBytes: afterSeed["memory.current"], endBytes: end["memory.current"], peakBytes: end["memory.peak"] },
          seedServerCpuMs: round((afterSeed.usage_usec - afterStart.usage_usec) / 1000, 1), workloads });
        console.log(`block ${block} ${config}`, workloads.map((w) => `${w.workloadId}:${w.serverCpuUsPerOp}us/${w.clientCpuUsPerOp}us`).join(" "), `peak ${(end["memory.peak"] / 2 ** 20).toFixed(0)}MiB`);
      } finally { await client.close(); }
    }
  }
  stopAll({ volumes: true });
  // tổng hợp: trung vị qua khối, và so sánh cặp trong khối
  const key = (c, w) => records.filter((r) => r.config === c).map((r) => ({ block: r.block, ...r.workloads.find((x) => `${x.workloadId}c${x.concurrency}` === w) }));
  const wids = RCBD_WORKLOADS.map((w) => `${w.workloadId}c${w.concurrency}`);
  const table = {};
  for (const c of ALL_CONFIGS) {
    table[c] = Object.fromEntries(wids.map((w) => { const rows = key(c, w); return [w, { serverCpuUsPerOp: round(median(rows.map((x) => x.serverCpuUsPerOp)), 2), clientCpuUsPerOp: round(median(rows.map((x) => x.clientCpuUsPerOp)), 2), p50Ms: round(median(rows.map((x) => x.p50Ms)), 4), nrThrottled: rows.reduce((s, x) => s + x.nrThrottled, 0) }]; }));
    const recs = records.filter((r) => r.config === c);
    table[c].memoryPeakMiB = round(median(recs.map((r) => r.memory.peakBytes)) / 2 ** 20, 1);
    table[c].memoryEndMiB = round(median(recs.map((r) => r.memory.endBytes)) / 2 ** 20, 1);
  }
  const pairs = [["C1", "C0"], ["C2", "C1"], ["C3", "C2"], ["C4", "C3"], ["C5", "C4"], ["C4", "C0"]];
  const comparisons = pairs.map(([t, b]) => {
    const per = wids.map((w) => { const T = key(t, w), B = key(b, w); const r = T.map((x) => 100 * (x.serverCpuUsPerOp / B.find((y) => y.block === x.block).serverCpuUsPerOp - 1)); return [w, round(median(r), 2)]; });
    const cl = wids.map((w) => { const T = key(t, w), B = key(b, w); const r = T.map((x) => 100 * (x.clientCpuUsPerOp / B.find((y) => y.block === x.block).clientCpuUsPerOp - 1)); return [w, round(median(r), 2)]; });
    return { comparison: `${t}/${b}`, serverCpuPerOpChangePercent: Object.fromEntries(per), serverCpuLayerMedianPercent: round(median(per.map((x) => x[1])), 2), clientCpuPerOpChangePercent: Object.fromEntries(cl), clientCpuLayerMedianPercent: round(median(cl.map((x) => x[1])), 2) };
  });
  console.log(JSON.stringify(comparisons, null, 1));
  await save("resources", { blocks: BLOCKS, operations: OPS, aggregationOperations: AGG, warmup: WARM, seed: SEED, account: "app (application_user)", design, table, comparisons, records,
    notes: ["CPU phía server = hiệu usage_usec của cgroup container trước và sau mỗi workload, trừ chi phí của chính lệnh docker exec (đo 4 lần mỗi container, lấy trung vị).",
      "CPU phía client = process.cpuUsage() của tiến trình Node chạy benchmark; với C4, C5 phần này gồm mã hóa và giải mã CSFLE ở client.",
      "memory.peak là đỉnh từ lúc container khởi động, gồm cả lúc nạp dữ liệu."] });
}

// ------------------------------------------------------------------ noise
async function noise() {
  const ROUNDS = 20, OPS = 1000, CONFIG = "C2";
  const specs = [{ workloadId: "W8", workload: "CONCURRENT_READ", concurrency: 10 }, { workloadId: "W9", workload: "CONCURRENT_WRITE", concurrency: 10 }, { workloadId: "W3", workload: "READ_BY_INDEX", concurrency: 1 }];
  startConfig(CONFIG, { fresh: true });
  const container = containerName(CONFIG);
  const dataset = await seedDatabase(CONFIG, { outputDir: path.join(OUT, "datasets") });
  const settings = connectionSettings(CONFIG, "app", { maxPoolSize: 20 });
  const client = new MongoClient(settings.uri, settings.options);
  const runs = []; const order = [];
  const hist = monitorEventLoopDelay({ resolution: 1 }); hist.enable();
  try {
    await client.connect();
    const context = { config: CONFIG, database: client.db("secure_hr_db"), datasetSize: dataset.employeeCount };
    for (const s of specs) await executeWorkload(s, context, { operations: 200, aggregationOperations: 3, repetition: 0, warmup: true });
    for (let r = 1; r <= ROUNDS; r += 1) {
      const cells = shuffle(["2", "4"].flatMap((cpus) => specs.map((s) => ({ cpus, s }))), SEED + r * 7919);
      order.push(cells.map((c) => `${c.s.workloadId}@${c.cpus}`));
      for (const { cpus, s } of cells) {
        execFileSync("docker", ["update", "--cpus", cpus, container]);
        const before = readCgroup(container); hist.reset();
        const result = await executeWorkload(s, context, { operations: OPS, aggregationOperations: 3, repetition: 200 + r, warmup: false });
        const after = readCgroup(container); const d = cgDelta(before, after);
        const lat = [...result.latenciesMs].sort((a, b) => a - b);
        runs.push({ round: r, cpus: Number(cpus), cpuMax: after["cpu.max"], workloadId: s.workloadId, concurrency: s.concurrency, errors: result.errors.length,
          p50Ms: round(percentile(lat, 0.5), 4), p95Ms: round(percentile(lat, 0.95), 4), p99Ms: round(percentile(lat, 0.99), 4), maxMs: round(lat.at(-1), 3), durationMs: round(result.totalDurationMs, 2),
          serverCpuMs: round(d.cpuMs, 2), nrPeriods: d.nrPeriods, nrThrottled: d.nrThrottled, throttledMs: round(d.throttledMs, 2),
          clientEventLoopDelayMs: { p50: round(hist.percentile(50) / 1e6, 3), p99: round(hist.percentile(99) / 1e6, 3), max: round(hist.max / 1e6, 3) } });
      }
      console.log("round", r, runs.slice(-6).map((x) => `${x.workloadId}@${x.cpus}:${x.p50Ms}/thr${x.nrThrottled}`).join(" "));
    }
  } finally { hist.disable(); await client.close(); stopConfig(CONFIG, { volumes: true }); }
  const summary = {};
  for (const s of specs) for (const cpus of [2, 4]) {
    const rs = runs.filter((x) => x.workloadId === s.workloadId && x.cpus === cpus); const p = rs.map((x) => x.p50Ms).sort((a, b) => a - b);
    const med = percentile(p, 0.5);
    summary[`${s.workloadId}c${s.concurrency}@${cpus}cpu`] = { runs: rs.length, p50Median: round(med, 4), p50IqrOverMedianPercent: round(100 * (percentile(p, 0.75) - percentile(p, 0.25)) / med, 1),
      p50MaxOverMedian: round(p.at(-1) / med, 2), runsOver1_5xMedian: p.filter((x) => x > 1.5 * med).length, p95Median: round(median(rs.map((x) => x.p95Ms)), 3),
      runsThrottled: rs.filter((x) => x.nrThrottled > 0).length, throttledMsTotal: round(rs.reduce((a, x) => a + x.throttledMs, 0), 1), eventLoopMaxMsMedian: round(median(rs.map((x) => x.clientEventLoopDelayMs.max)), 2) };
  }
  // tương quan giữa đuôi chậm và độ trễ event loop phía client
  const slow = runs.map((x) => ({ ...x, rel: x.p50Ms / summary[`${x.workloadId}c${x.concurrency}@${x.cpus}cpu`].p50Median }));
  console.log(JSON.stringify(summary, null, 1));
  await save("noise", { config: CONFIG, rounds: ROUNDS, operations: OPS, account: "app (application_user)", factor: "docker update --cpus 2 | 4 trên cùng container, xen kẽ ngẫu nhiên trong mỗi vòng", datasetSha256: dataset.logicalDatasetSha256, order, summary,
    slowestRuns: slow.sort((a, b) => b.rel - a.rel).slice(0, 8).map((x) => ({ round: x.round, workload: `${x.workloadId}c${x.concurrency}`, cpus: x.cpus, p50Ms: x.p50Ms, relToMedian: round(x.rel, 2), nrThrottled: x.nrThrottled, eventLoopMaxMs: x.clientEventLoopDelayMs.max })), runs });
}

// ------------------------------------------------------------------ order-e4
async function orderE4() {
  const SIZE = 10_000, DSEED = 20_260_822, REPS = 10, LOOKUPS = 1000, SCAN = 5;
  const DET = "AEAD_AES_256_CBC_HMAC_SHA_512-Deterministic", RND = "AEAD_AES_256_CBC_HMAC_SHA_512-Random";
  startConfig("C4", { fresh: true });
  await seedDatabase("C4", { outputDir: path.join(OUT, "datasets") });
  const rootS = connectionSettings("C4", "root", { maxPoolSize: 10 });
  const root = new MongoClient(rootS.uri, rootS.options);
  const user = "e19_reader"; const pwd = randomBytes(24).toString("base64url");
  const blindKey = randomBytes(32); const tag = (v) => createHmac("sha256", blindKey).update(String(v)).digest("base64");
  let reader;
  try {
    await root.connect();
    const { clientEncryption: rootCe, keyId } = await ensureDataKey(root);
    const db = root.db("crypto_lab"); await db.dropDatabase();
    const random = mulberry32(DSEED); const docs = Array.from({ length: SIZE }, (_, i) => createEmployee(i + 1, random));
    const enc = (v, a) => rootCe.encrypt(v, { keyId, algorithm: a });
    const build = async (name, transform, index) => {
      const c = db.collection(`eq_${name}`); const stored = [];
      for (const d of docs) stored.push(await transform(d));
      for (let s = 0; s < stored.length; s += 1000) await c.insertMany(stored.slice(s, s + 1000));
      if (index) await c.createIndex(index);
    };
    console.log("dựng P, D, R, H (root, chỉ để chuẩn bị) ...");
    await build("P", async (d) => d, { citizenId: 1 });
    await build("D", async (d) => ({ ...d, citizenId: await enc(d.citizenId, DET), salary: await enc(d.salary, DET), bankAccount: await enc(d.bankAccount, DET) }), { citizenId: 1 });
    await build("R", async (d) => ({ ...d, citizenId: await enc(d.citizenId, RND), salary: await enc(d.salary, RND), bankAccount: await enc(d.bankAccount, RND) }), null);
    await build("H", async (d) => ({ ...d, citizenIdTag: tag(d.citizenId), citizenId: await enc(d.citizenId, RND), salary: await enc(d.salary, RND), bankAccount: await enc(d.bankAccount, RND) }), { citizenIdTag: 1 });
    const admin = root.db("admin");
    await admin.command({ createRole: "e19_crypto_reader", privileges: [{ resource: { db: "crypto_lab", collection: "" }, actions: ["find"] }, { resource: { db: "encryption", collection: "__keyVault" }, actions: ["find"] }], roles: [] });
    await admin.command({ createUser: user, pwd, roles: [{ role: "e19_crypto_reader", db: "admin" }], mechanisms: ["SCRAM-SHA-256"] });
    const base = connectionSettings("C4", "none", { maxPoolSize: 10 });
    const uri = base.uri.replace("mongodb://", `mongodb://${user}:${encodeURIComponent(pwd)}@`) + "&authSource=admin&authMechanism=SCRAM-SHA-256";
    reader = new MongoClient(uri, base.options); await reader.connect();
    const ce = createClientEncryption(reader);
    const rdb = reader.db("crypto_lab"); const col = (n) => rdb.collection(`eq_${n}`);
    const fns = {
      P: async (cid) => col("P").findOne({ citizenId: cid }),
      D: async (cid) => { const f = await col("D").findOne({ citizenId: await ce.encrypt(cid, { keyId, algorithm: DET }) }); return f && { ...f, citizenId: await ce.decrypt(f.citizenId) }; },
      H: async (cid) => { const f = await col("H").findOne({ citizenIdTag: tag(cid) }); return f && { ...f, citizenId: await ce.decrypt(f.citizenId) }; },
      R: async (cid) => { const cur = col("R").find({}, { projection: { citizenId: 1 } }); for await (const c of cur) { if ((await ce.decrypt(c.citizenId)) === cid) { await cur.close(); return col("R").findOne({ _id: c._id }); } } return null; }
    };
    const all = { P: [], D: [], H: [], R: [] }; const perRep = { P: [], D: [], H: [], R: [] }; const order = [];
    for (let rep = 1; rep <= REPS; rep += 1) {
      const names = shuffle(["P", "D", "H", "R"], SEED + rep * 7919); order.push(names);
      for (const name of names) {
        const count = name === "R" ? SCAN : LOOKUPS; const pick = mulberry32(DSEED + rep * 31);
        for (let w = 0; w < Math.min(50, count); w += 1) await fns[name](docs[Math.floor(pick() * SIZE)].citizenId);
        const s = [];
        for (let i = 0; i < count; i += 1) {
          const t = docs[Math.floor(pick() * SIZE)]; const st = performance.now(); const f = await fns[name](t.citizenId); s.push(performance.now() - st);
          if (!f || f.employeeCode !== t.employeeCode) throw new Error(`${name} sai document`);
        }
        all[name].push(...s); perRep[name].push(stats(s));
      }
      console.log("rep", rep, names.join(">"), Object.fromEntries(Object.entries(perRep).map(([k, v]) => [k, v.at(-1)?.p50Ms])));
    }
    const summary = Object.fromEntries(Object.entries(all).map(([k, v]) => [k, { ...stats(v), p50MedianOverReps: round(median(perRep[k].map((x) => x.p50Ms)), 4) }]));
    for (const k of ["D", "H", "R"]) summary[k].p50RatioVsP = round(summary[k].p50Ms / summary.P.p50Ms, 2);
    console.log(JSON.stringify(summary, null, 1));
    await save("order-e4", { server: "C4 (SCRAM-SHA-256 + requireTLS)", account: `${user}: chỉ find trên crypto_lab và encryption.__keyVault (root chỉ dùng để dựng collection và tạo tài khoản)`,
      repetitions: REPS, lookups: { P: LOOKUPS, D: LOOKUPS, H: LOOKUPS, R: SCAN }, warmup: "50 (R 5) mỗi lần lặp", order, summary, perRep });
  } finally {
    await reader?.close(); await root.close(); stopConfig("C4", { volumes: true });
  }
}

// ------------------------------------------------------------------ order-e6
async function orderE6() {
  const SIZE = 10_000, DSEED = 20_260_822, REPS = 10, LOOKUPS = 1000, INSERTS = 500, CONT = 8;
  const RANGE = { min: 0, max: 100_000_000, sparsity: Long.fromNumber(2), trimFactor: 6 };
  const DET = "AEAD_AES_256_CBC_HMAC_SHA_512-Deterministic", RND = "AEAD_AES_256_CBC_HMAC_SHA_512-Random";
  const kv = "encryption.__keyVault";
  const status = await startReplicaSet({ fresh: true });
  const kms = { local: { key: loadLocalMasterKey() } };
  const r = rsSettings(0, "root"); const a = rsSettings(0, "app");
  const root = new MongoClient(r.uri, r.options);
  const appKeyVault = new MongoClient(a.uri, a.options); // client thường để đọc key vault (find), tránh listCollections trên db encryption
  const auto = { keyVaultNamespace: kv, kmsProviders: kms, keyVaultClient: appKeyVault, bypassQueryAnalysis: true, extraOptions: { cryptSharedLibRequired: false, mongocryptdBypassSpawn: true } };
  const app = new MongoClient(a.uri, { ...a.options, autoEncryption: auto });
  try {
    await root.connect();
    const rootCe = new ClientEncryption(root, { keyVaultNamespace: kv, kmsProviders: kms });
    const db = root.db("crypto_rs"); await db.dropDatabase();
    const detKey = await rootCe.createDataKey("local", { keyAltNames: ["e19-deterministic"] });
    const { encryptedFields } = await rootCe.createEncryptedCollection(db, "employees_qe", { provider: "local", createCollectionOptions: { encryptedFields: { fields: [
      { path: "citizenId", bsonType: "string", keyId: null, queries: { queryType: "equality", contention: CONT } },
      { path: "salary", bsonType: "int", keyId: null, queries: { queryType: "range", min: RANGE.min, max: RANGE.max, sparsity: 2, trimFactor: RANGE.trimFactor, contention: CONT } },
      { path: "bankAccount", bsonType: "string", keyId: null }] } } });
    const [cidKey, salKey, bankKey] = encryptedFields.fields.map((f) => f.keyId);
    await db.createCollection("employees_p"); await db.createCollection("employees_d");
    await appKeyVault.connect(); await app.connect();
    const ce = new ClientEncryption(appKeyVault, { keyVaultNamespace: kv, kmsProviders: kms });
    const edb = app.db("crypto_rs");
    const qe = async (d) => ({ ...d, citizenId: await ce.encrypt(d.citizenId, { keyId: cidKey, algorithm: "Indexed", contentionFactor: CONT }), salary: await ce.encrypt(d.salary, { keyId: salKey, algorithm: "Range", contentionFactor: CONT, rangeOptions: RANGE }), bankAccount: await ce.encrypt(d.bankAccount, { keyId: bankKey, algorithm: "Unindexed" }) });
    const det = async (d) => ({ ...d, citizenId: await ce.encrypt(d.citizenId, { keyId: detKey, algorithm: DET }), salary: await ce.encrypt(d.salary, { keyId: detKey, algorithm: RND }), bankAccount: await ce.encrypt(d.bankAccount, { keyId: detKey, algorithm: RND }) });
    const variants = { P: { coll: edb.collection("employees_p"), transform: async (d) => d }, D: { coll: edb.collection("employees_d"), transform: det }, QE: { coll: edb.collection("employees_qe"), transform: qe } };
    const random = mulberry32(DSEED); const docs = Array.from({ length: SIZE }, (_, i) => createEmployee(i + 1, random));
    for (const [name, v] of Object.entries(variants)) {
      for (let s = 0; s < SIZE; s += 500) { const b = []; for (const d of docs.slice(s, s + 500)) b.push(await v.transform(d)); await v.coll.insertMany(b, { ordered: true }); }
      console.log("nạp", name);
    }
    await db.collection("employees_p").createIndex({ citizenId: 1 }); await db.collection("employees_d").createIndex({ citizenId: 1 });
    const eq = {
      P: (d) => variants.P.coll.findOne({ citizenId: d.citizenId }),
      D: async (d) => variants.D.coll.findOne({ citizenId: await ce.encrypt(d.citizenId, { keyId: detKey, algorithm: DET }) }),
      QE: async (d) => variants.QE.coll.findOne({ citizenId: await ce.encrypt(d.citizenId, { keyId: cidKey, algorithm: "Indexed", queryType: "equality", contentionFactor: CONT }) })
    };
    const ins = { P: [], D: [], QE: [] }; const eqs = { P: [], D: [], QE: [] }; const perRep = []; const order = [];
    for (let rep = 1; rep <= REPS; rep += 1) {
      const iOrder = shuffle(["P", "D", "QE"], SEED + rep * 7919); const eOrder = shuffle(["P", "D", "QE"], SEED + rep * 104729); order.push({ rep, insert: iOrder, equality: eOrder });
      const row = { rep };
      for (const name of iOrder) {
        const v = variants[name]; const s = [];
        for (let i = -10; i < INSERTS; i += 1) {
          const { _id, ...d } = createEmployee(SIZE + 1 + rep * 100_000 + (i + 100), mulberry32(rep * 7 + i + 1000));
          const doc = await v.transform({ ...d, employeeCode: `E19I-${name}-${rep}-${i + 10}` });
          const t = performance.now(); await v.coll.insertOne(doc, { writeConcern: { w: "majority" } }); if (i >= 0) s.push(performance.now() - t);
        }
        ins[name].push(...s); row[`insert_${name}`] = stats(s);
      }
      for (const name of eOrder) {
        const pick = mulberry32(DSEED + rep * 31); const s = [];
        for (let i = -20; i < LOOKUPS; i += 1) {
          const d = docs[Math.floor(pick() * SIZE)]; const t = performance.now(); const f = await eq[name](d); const ms = performance.now() - t;
          if (!f || f.employeeCode !== d.employeeCode || f.citizenId !== d.citizenId) throw new Error(`equality ${name} sai document`);
          if (i >= 0) s.push(ms);
        }
        eqs[name].push(...s); row[`equality_${name}`] = stats(s);
      }
      perRep.push(row);
      console.log("rep", rep, iOrder.join(">"), ["P", "D", "QE"].map((n) => `${n}:ins p50 ${row[`insert_${n}`].p50Ms} p95 ${row[`insert_${n}`].p95Ms} eq ${row[`equality_${n}`].p50Ms}`).join(" | "));
    }
    for (const v of Object.values(variants)) await v.coll.deleteMany({ employeeCode: { $regex: "^E19I-" } });
    const summary = { insert: Object.fromEntries(Object.entries(ins).map(([k, v]) => [k, stats(v)])), equality: Object.fromEntries(Object.entries(eqs).map(([k, v]) => [k, stats(v)])) };
    summary.insertP95PerRep = Object.fromEntries(["P", "D", "QE"].map((n) => [n, perRep.map((x) => x[`insert_${n}`].p95Ms)]));
    console.log(JSON.stringify(summary, null, 1));
    await save("order-e6", { topology: status.members.map((m) => `${m.name} ${m.stateStr}`), account: "app (role qe_application: find/insert/update/remove trên crypto_rs, find trên key vault); root chỉ tạo khóa và collection",
      repetitions: REPS, inserts: INSERTS, lookups: LOOKUPS, writeConcern: "majority", order, summary, perRep });
    await db.dropDatabase();
  } finally {
    await app.close().catch(() => {}); await appKeyVault.close().catch(() => {}); await root.close().catch(() => {}); stopReplicaSet();
  }
}

// ------------------------------------------------------------------ idle
/** CPU nền của mongod khi không có tải, để đọc đúng số CPU/thao tác của phần resources. */
async function idle() {
  const WINDOWS = 6, SECONDS = 10; const rows = [];
  const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
  for (const config of shuffle(ALL_CONFIGS, SEED + 17)) {
    startConfig(config, { fresh: true });
    const container = containerName(config);
    await seedDatabase(config, { outputDir: path.join(OUT, "datasets") });
    const overheadMs = cgOverhead(container);
    await sleep(15_000);
    const rates = [];
    for (let w = 0; w < WINDOWS; w += 1) {
      const a = readCgroup(container); const t = performance.now(); await sleep(SECONDS * 1000); const b = readCgroup(container);
      rates.push(((b.usage_usec - a.usage_usec) / 1000 - overheadMs) / ((performance.now() - t) / 1000));
    }
    rows.push({ config, cgroupReadOverheadMs: overheadMs, idleCpuMsPerSecond: rates.map((x) => round(x, 2)), medianIdleCpuMsPerSecond: round(median(rates), 2) });
    console.log(config, rows.at(-1).idleCpuMsPerSecond.join(" "));
  }
  stopAll({ volumes: true });
  await save("idle", { windows: WINDOWS, secondsPerWindow: SECONDS, waitAfterSeedSeconds: 15, rows,
    notes: ["CPU của container khi không có client nào gửi lệnh, sau khi nạp dữ liệu; đơn vị ms CPU trên mỗi giây (1000 = một lõi)."] });
}

const parts = { idle, "view-guard": viewGuard, resources, noise, "order-e4": orderE4, "order-e6": orderE6 };
const which = process.argv[2];
if (!parts[which]) { console.error(`Dùng: ${Object.keys(parts).join(" | ")}`); process.exit(2); }
parts[which]().catch((e) => { console.error(e); process.exitCode = 1; });
