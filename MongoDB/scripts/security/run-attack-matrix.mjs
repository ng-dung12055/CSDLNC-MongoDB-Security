/**
 * Empirical threat-control matrix: runs the same nine attacks against every
 * configuration C0-C5 and records whether each attack SUCCEEDED or was BLOCKED,
 * and by which control. Unlike SEC01-SEC15 (which only verifies C4 policies), this
 * shows *where along the C0 -> C5 chain* each threat is actually closed.
 *
 * Usage:  node scripts/security/run-attack-matrix.mjs [C0 C1 ... C5]
 * Output: benchmark/extension/attack-matrix/attack-matrix.{json,csv,md}
 */
import { execFile } from "node:child_process";
import { mkdir, writeFile } from "node:fs/promises";
import { fileURLToPath } from "node:url";
import { promisify } from "node:util";
import path from "node:path";
import { Binary, MongoClient } from "mongodb";
import { ALL_CONFIGS, CONFIGS, connectionSettings, containerName, normalizeConfig, projectName, rootDir } from "../lib/config.mjs";
import { employeeObjectId } from "../lib/dataset.mjs";
import { createClientEncryption } from "../lib/encryption.mjs";
import { safeEmployeeLookup, vulnerableEmployeeLookup } from "../lib/input-guard.mjs";
import { startConfig, stopConfig } from "../lab.mjs";
import { seedDatabase } from "../seed/seed.mjs";
import { startSniffingProxy, looksLikeTls } from "./lib/sniffing-proxy.mjs";
import { EXPECTED, errorInfo, matches } from "./lib/outcome-classifier.mjs";

const execFileAsync = promisify(execFile);
const defaultOutputDir = path.join(rootDir, "benchmark", "extension", "attack-matrix");
const MONGO_IMAGE = "mongo:8.0.13-noble";
const EMP1 = employeeObjectId(1);
const MARKERS = {
  citizenId: "SYN-CID-00000001",
  bankAccount: "SYN-BANK-0000000001",
  fullName: "Nhan Vien Gia Lap 000001"
};

export const ATTACKS = [
  { id: "A1", threat: "T1", title: "Đọc dữ liệu không xác thực", attacker: "Client bất kỳ trong mạng lab, không credential" },
  { id: "A2", threat: "T2", title: "Lạm quyền tài khoản ứng dụng (đọc salaries, drop collection)", attacker: "Tài khoản ứng dụng bị chiếm (SQLi/RCE ở backend)" },
  { id: "A3", threat: "T2/T5", title: "Nhân viên quyền thấp đọc citizenId/salary/bankAccount", attacker: "Insider hr_staff (C1: tài khoản dùng chung)" },
  { id: "A4", threat: "T4", title: "Nghe lén đường truyền (passive on-path)", attacker: "Thiết bị trung gian chụp gói tin" },
  { id: "A5", threat: "T5", title: "DBA/root hoặc server bị chiếm đọc trường nhạy cảm", attacker: "Quản trị viên CSDL / kẻ chiếm quyền root" },
  { id: "A6", threat: "T5", title: "Đánh cắp file dữ liệu/backup rồi mở bằng mongod --noauth", attacker: "Kẻ có bản sao volume/đĩa/backup" },
  { id: "A7", threat: "T7", title: "Server-side JavaScript injection ($where)", attacker: "Tài khoản ứng dụng gửi filter chứa JavaScript" },
  { id: "A8", threat: "T7", title: "NoSQL operator injection ({\"$ne\": null}) qua API", attacker: "Người dùng cuối gửi JSON độc hại" },
  { id: "A9", threat: "T8", title: "Ghi trường nhạy cảm dạng plaintext (client bỏ qua mã hóa)", attacker: "Client lỗi/độc hại có quyền insert" }
];

function short(error) {
  return String(error?.message ?? error).replace(/\s+/g, " ").slice(0, 220);
}

// Since 19/12/2026 (E21) a failure keeps its error class and code, so that BLOCKED is recorded only for
// the expected refusal; anything else becomes ERROR (inconclusive) instead of BLOCKED.
async function attempt(callback) {
  try {
    return { ok: true, value: await callback() };
  } catch (error) {
    return { ok: false, error: short(error), info: errorInfo(error) };
  }
}

function inconclusive(detail, evidence = {}) {
  return { outcome: "ERROR", control: "—", detail: `Inconclusive (not counted as BLOCKED): ${detail}`, evidence };
}

function refusal(r, expected) {
  return !r.ok && matches(r.info, expected);
}

function errorTag(r) {
  return r?.info ? `${r.info.name ?? "?"}, code ${r.info.code ?? "none"}: ${r.error}` : String(r?.error ?? "");
}

async function withClient(settings, callback) {
  const client = new MongoClient(settings.uri, { ...settings.options, serverSelectionTimeoutMS: 4000 });
  try {
    await client.connect();
    return await callback(client);
  } finally {
    await client.close().catch(() => {});
  }
}

function result(succeeded, control, detail, evidence = {}) {
  return { outcome: succeeded ? "SUCCEEDED" : "BLOCKED", control: succeeded ? "—" : control, detail, evidence };
}

function isCiphertext(value) {
  return value instanceof Binary && value.sub_type === 6;
}

function a3Persona(config) {
  if (config === "C0") return "none";
  if (config === "C1") return "app";
  return "hr_staff";
}

async function runAttacks(config) {
  const features = CONFIGS[config];
  const root = connectionSettings(config, "root");
  const app = connectionSettings(config, "app");
  const out = {};

  // A1 ─ unauthenticated read
  {
    const r = await attempt(() => withClient(connectionSettings(config, "none"), (c) => c.db("secure_hr_db").collection("employees").findOne({ _id: EMP1 })));
    if (r.ok && r.value) out.A1 = result(true, null, "Đọc được document nhân viên mà không cần đăng nhập.");
    else if (refusal(r, EXPECTED.unauthenticated)) out.A1 = result(false, "Authentication (SCRAM-SHA-256)", r.error, { code: r.info.code });
    else out.A1 = inconclusive(r.ok ? "Không trả về document." : errorTag(r));
  }

  // A3 ─ low-privilege insider reads sensitive fields
  {
    const persona = a3Persona(config);
    const settings = connectionSettings(config, persona);
    const r = await attempt(() => withClient(settings, async (client) => {
      const db = client.db("secure_hr_db");
      const base = await attempt(() => db.collection("employees").findOne({ _id: EMP1 }, { projection: { citizenId: 1, salary: 1, bankAccount: 1 } }));
      if (!base.ok) {
        if (!refusal(base, EXPECTED.unauthorized)) return { stage: "error", detail: `find trên employees: ${errorTag(base)}` };
        const view = features.hardened
          ? await attempt(() => db.collection("employees_directory").findOne({ _id: EMP1 }))
          : { ok: false, error: "no view" };
        if (!view.ok || !view.value) return { stage: "error", detail: `view employees_directory: ${view.ok ? "không trả về document" : errorTag(view)}` };
        const leaked = ["citizenId", "salary", "bankAccount"].some((field) => field in view.value);
        return { stage: "base-denied", baseError: errorTag(base), viewFields: Object.keys(view.value), leaked };
      }
      const doc = base.value;
      if (!doc) return { stage: "error", detail: "find trên employees không trả về document" };
      if (!isCiphertext(doc.citizenId)) return { stage: "plaintext", salaryType: typeof doc.salary, leaked: true };
      // Worst case for the defender: the insider even holds the KMS master key file.
      const decrypt = await attempt(() => createClientEncryption(client).decrypt(doc.citizenId));
      if (!decrypt.ok && !refusal(decrypt, EXPECTED.unauthorized)) return { stage: "error", detail: `decrypt: ${errorTag(decrypt)}` };
      return { stage: "ciphertext", decryptError: decrypt.error, leaked: decrypt.ok };
    }));
    const persona_ = { none: "anonymous", app: "application_benchmark (readWrite, dùng chung)", hr_staff: "hr_staff" }[persona];
    if (!r.ok) out.A3 = inconclusive(`kết nối bằng ${persona_}: ${errorTag(r)}`, { persona: persona_ });
    else if (r.value.stage === "error") out.A3 = inconclusive(r.value.detail, { persona: persona_ });
    else if (r.value.stage === "plaintext") out.A3 = result(true, null, `${persona_} đọc được citizenId/salary/bankAccount dạng rõ.`, { persona: persona_ });
    else if (r.value.stage === "ciphertext") out.A3 = r.value.leaked
      ? result(true, null, "Giải mã được ciphertext.", { persona: persona_ })
      : result(false, "CSFLE + RBAC trên key vault", `Chỉ thấy BSON Binary subtype 6; giải mã thất bại: ${r.value.decryptError}`, { persona: persona_ });
    else out.A3 = r.value.leaked
      ? result(true, null, "View làm lộ trường nhạy cảm.", { persona: persona_ })
      : result(false, "RBAC + view employees_directory", `find trên employees bị từ chối; view chỉ trả về: ${r.value.viewFields.join(", ")}`, { persona: persona_, baseError: r.value.baseError });
  }

  // A4 ─ passive eavesdropping through an on-path proxy
  {
    const proxy = await startSniffingProxy({ targetHost: app.host, targetPort: app.port });
    const viaProxy = connectionSettings(config, "app", { port: proxy.port });
    const r = await attempt(() => withClient(viaProxy, (c) => c.db("secure_hr_db").collection("employees").findOne({ _id: EMP1 })));
    await new Promise((resolve) => setTimeout(resolve, 100));
    const { clientToServer, serverToClient } = proxy.captured();
    await proxy.stop();
    const wire = Buffer.concat([clientToServer, serverToClient]);
    const visible = Object.fromEntries(Object.entries(MARKERS).map(([field, marker]) => [field, wire.includes(Buffer.from(marker, "utf8"))]));
    const evidence = { bytesCaptured: wire.length, tlsHandshakeObserved: looksLikeTls(clientToServer), plaintextVisible: visible, readSucceeded: r.ok };
    if (visible.citizenId || visible.fullName) out.A4 = result(true, null, `Chụp ${wire.length} byte; thấy plaintext: ${Object.entries(visible).filter(([, v]) => v).map(([k]) => k).join(", ")}.`, evidence);
    // BLOCKED only if the read went through the proxy and the captured bytes are TLS records.
    else if (r.ok && r.value && evidence.tlsHandshakeObserved) out.A4 = result(false, "TLS (requireTLS)", `Chụp ${wire.length} byte bản ghi TLS; không có marker plaintext nào.`, evidence);
    else out.A4 = inconclusive(`đọc qua proxy ${r.ok ? (r.value ? "thành công" : "không trả về document") : `thất bại (${errorTag(r)})`}; tlsHandshakeObserved=${evidence.tlsHandshakeObserved}`, evidence);
  }

  // A5 ─ DBA / compromised server reads stored document
  {
    const r = await attempt(() => withClient(root, (c) => c.db("secure_hr_db").collection("employees").findOne({ _id: EMP1 })));
    if (!r.ok || !r.value) out.A5 = inconclusive(r.ok ? "root không đọc được document EMP000001" : errorTag(r));
    else if (isCiphertext(r.value.citizenId) && isCiphertext(r.value.salary) && isCiphertext(r.value.bankAccount)) {
      out.A5 = result(false, "Explicit CSFLE", `root chỉ thấy BSON Binary subtype 6; fullName vẫn rõ: ${typeof r.value.fullName === "string"}.`);
    } else out.A5 = result(true, null, "root/DBA đọc được 3 trường nhạy cảm dạng rõ.");
  }

  // A7 ─ server-side JavaScript via $where
  {
    const r = await attempt(() => withClient(app, (c) => c.db("secure_hr_db").collection("employees").find({ $where: "return this.active === true" }).limit(1).toArray()));
    if (r.ok && r.value.length === 1) out.A7 = result(true, null, "Server thực thi JavaScript do client gửi trong $where.");
    else if (refusal(r, EXPECTED.javascriptDisabled)) out.A7 = result(false, "security.javascriptEnabled=false", r.error, { code: r.info.code });
    else out.A7 = inconclusive(r.ok ? "Không trả về document." : errorTag(r));
  }

  // A8 ─ NoSQL operator injection through an API handler
  {
    const body = JSON.parse('{"code": {"$ne": null}, "email": {"$ne": null}}');
    const handler = features.hardened ? safeEmployeeLookup : vulnerableEmployeeLookup;
    const r = await attempt(() => withClient(app, (c) => handler(c.db("secure_hr_db").collection("employees"), body)));
    let legit = null;
    if (features.hardened) {
      const ok = await attempt(() => withClient(app, (c) => safeEmployeeLookup(c.db("secure_hr_db").collection("employees"), { code: "EMP000001", email: "employee000001@example.invalid" })));
      legit = ok.ok && Boolean(ok.value);
    }
    if (r.ok && r.value) out.A8 = result(true, null, `Handler ${handler.name} trả về ${r.value.employeeCode} với payload {"$ne": null}.`, { handler: handler.name });
    // BLOCKED only if the guard itself threw InputValidationError and a legitimate lookup still works.
    else if (refusal(r, EXPECTED.inputGuard) && legit === true) out.A8 = result(false, "Input validation tầng ứng dụng", r.error, { handler: handler.name, legitimateLookupStillWorks: legit });
    else out.A8 = inconclusive(r.ok ? "Không trả về document." : errorTag(r), { handler: handler.name, legitimateLookupStillWorks: legit });
  }

  // A9 ─ plaintext sensitive write that bypasses client-side encryption
  {
    const doc = {
      employeeCode: "ATTACK-A9-PLAINTEXT",
      fullName: "Attack A9",
      departmentId: "DEP001",
      email: "attack-a9@example.invalid",
      citizenId: "SYN-CID-A9-PLAINTEXT",
      salary: 99_000_000,
      bankAccount: "SYN-BANK-A9-PLAINTEXT",
      active: true,
      createdAt: new Date()
    };
    const r = await attempt(() => withClient(app, (c) => c.db("secure_hr_db").collection("employees").insertOne(doc)));
    if (r.ok) await withClient(root, (c) => c.db("secure_hr_db").collection("employees").deleteOne({ employeeCode: doc.employeeCode }));
    if (r.ok) out.A9 = result(true, null, "Server chấp nhận salary/citizenId/bankAccount dạng rõ dù thiết kế yêu cầu mã hóa.");
    else if (refusal(r, EXPECTED.validation)) out.A9 = result(false, "$jsonSchema validator (bsonType binData)", r.error, { code: r.info.code });
    else out.A9 = inconclusive(errorTag(r));
  }

  // A2 ─ over-privileged application account (destructive part runs on a canary)
  {
    await withClient(root, (c) => c.db("secure_hr_db").collection("attack_canary").insertOne({ _id: "canary" }));
    const readSalaries = await attempt(() => withClient(app, (c) => c.db("secure_hr_db").collection("salaries").findOne({})));
    const drop = await attempt(() => withClient(app, (c) => c.db("secure_hr_db").collection("attack_canary").drop()));
    const succeeded = (readSalaries.ok && readSalaries.value !== null) || drop.ok;
    if (succeeded) out.A2 = result(true, null, `đọc salaries=${readSalaries.ok ? "được" : "không"}; drop collection=${drop.ok ? "được" : "không"}.`);
    else if (refusal(readSalaries, EXPECTED.unauthorized) && refusal(drop, EXPECTED.unauthorized)) out.A2 = result(false, "Least-privilege custom role", `salaries: ${readSalaries.error}; drop: ${drop.error}`, { codes: [readSalaries.info.code, drop.info.code] });
    else out.A2 = inconclusive(`salaries: ${readSalaries.ok ? "không có document" : errorTag(readSalaries)}; drop: ${errorTag(drop)}`);
  }

  // A6 ─ stolen data files opened in the attacker's own mongod without auth
  {
    const volume = `${projectName(config)}_mongodb-data`;
    await withClient(root, (c) => c.db("admin").command({ fsync: 1, lock: true }));
    let stolen;
    try {
      const evalJs = [
        "const d = db.getSiblingDB(\"secure_hr_db\").employees.findOne({employeeCode: \"EMP000001\"});",
        "const kind = (v) => typeof v === \"string\" || typeof v === \"number\" ? typeof v : (v && v.sub_type !== undefined ? \"binary-subtype-\" + v.sub_type : typeof v);",
        "print(JSON.stringify({citizenId: kind(d.citizenId), salary: kind(d.salary), bankAccount: kind(d.bankAccount), fullName: kind(d.fullName), citizenIdValue: typeof d.citizenId === \"string\" ? d.citizenId : null}));"
      ].join(" ");
      const script = `cp -a /src /tmp/stolen && rm -f /tmp/stolen/mongod.lock && mongod --dbpath /tmp/stolen --port 28017 --bind_ip 127.0.0.1 --fork --logpath /tmp/mongod.log >/dev/null && mongosh --quiet --port 28017 --eval '${evalJs}'`;
      const { stdout } = await execFileAsync("docker", ["run", "--rm", "-v", `${volume}:/src:ro`, MONGO_IMAGE, "bash", "-c", script], { windowsHide: true, maxBuffer: 4 * 1024 * 1024 });
      stolen = JSON.parse(stdout.trim().split(/\r?\n/).at(-1));
    } finally {
      await withClient(root, (c) => c.db("admin").command({ fsyncUnlock: 1 }));
    }
    const leaked = ["citizenId", "salary", "bankAccount"].filter((field) => !String(stolen[field]).startsWith("binary-subtype-6"));
    out.A6 = leaked.length
      ? result(true, null, `mongod --noauth trên bản sao volume đọc được dạng rõ: ${leaked.join(", ")}.`, stolen)
      : result(false, "Explicit CSFLE", "Bản sao đĩa chỉ chứa ciphertext cho 3 trường nhạy cảm; fullName vẫn dạng rõ (không thuộc phạm vi mã hóa).", stolen);
  }

  return out;
}

function toCsv(rows) {
  const headers = ["config", "attackId", "threat", "title", "outcome", "control", "detail"];
  const escape = (value) => {
    const text = String(value ?? "");
    return /[",\r\n]/.test(text) ? `"${text.replaceAll('"', '""')}"` : text;
  };
  return `${headers.join(",")}\n${rows.map((row) => headers.map((header) => escape(row[header])).join(",")).join("\n")}\n`;
}

function toMarkdown(configs, matrix) {
  const header = `| Mã | Tấn công | ${configs.join(" | ")} |\n|---|---|${configs.map(() => ":-:").join("|")}|`;
  const label = (outcome) => ({ SUCCEEDED: "✗ thành công", BLOCKED: "✓ bị chặn", ERROR: "? không kết luận" })[outcome] ?? outcome;
  const lines = ATTACKS.map((attack) => `| ${attack.id} | ${attack.title} | ${configs.map((config) => label(matrix[config][attack.id].outcome)).join(" | ")} |`);
  const blocked = configs.map((config) => ATTACKS.filter((attack) => matrix[config][attack.id].outcome === "BLOCKED").length);
  return `${header}\n${lines.join("\n")}\n| | **Số tấn công bị chặn** | ${blocked.map((count) => `**${count}/${ATTACKS.length}**`).join(" | ")} |\n`;
}

async function preflight(config) {
  const identities = ["root", ...(CONFIGS[config].auth ? ["app"] : []), ...(CONFIGS[config].rbac === "least-privilege" || CONFIGS[config].hardened ? ["hr_staff"] : [])];
  const checks = [];
  for (const identity of identities) {
    const r = await attempt(() => withClient(connectionSettings(config, identity), async (client) => {
      const db = client.db(identity === "root" ? "admin" : "secure_hr_db");
      await db.command({ ping: 1 });
      return true;
    }));
    checks.push({ identity, ok: r.ok, ...(r.ok ? {} : { error: errorTag(r) }) });
  }
  return checks;
}

export async function runAttackMatrix(configsInput = ALL_CONFIGS, options = {}) {
  const outputDir = options.outputDir ?? defaultOutputDir;
  const configs = configsInput.map(normalizeConfig);
  const preflights = {};
  const startedAt = new Date().toISOString();
  const matrix = {};
  const datasets = {};
  for (const config of configs) {
    console.log(`\n=== ${config}: fresh start + seed`);
    startConfig(config, { fresh: true });
    const dataset = await seedDatabase(config, { outputDir: path.join(outputDir, "datasets") });
    datasets[config] = dataset.logicalDatasetSha256;
    preflights[config] = await preflight(config);
    if (!preflights[config].every((check) => check.ok)) throw new Error(`Preflight failed on ${config}; no verdict recorded: ${JSON.stringify(preflights[config])}`);
    matrix[config] = await runAttacks(config);
    for (const attack of ATTACKS) console.log(`${config} ${attack.id} ${matrix[config][attack.id].outcome.padEnd(9)} ${matrix[config][attack.id].control}`);
    stopConfig(config, { volumes: true });
  }
  const rows = configs.flatMap((config) => ATTACKS.map((attack) => ({ config, attackId: attack.id, threat: attack.threat, title: attack.title, ...matrix[config][attack.id] })));
  await mkdir(outputDir, { recursive: true });
  const report = {
    generatedAt: new Date().toISOString(),
    startedAt,
    container: containerName("C0").replace("-c0", "-cX"),
    note: "SUCCEEDED = tấn công đạt mục tiêu; BLOCKED = bị đúng control mong đợi chặn (mã lỗi hoặc loại lỗi khớp, xem scripts/security/lib/outcome-classifier.mjs); ERROR = không kết luận được (lỗi môi trường hoặc lỗi không mong đợi), không tính là BLOCKED. Mỗi cấu hình được dựng fresh và seed cùng dataset.",
    datasetChecksums: datasets,
    preflight: preflights,
    attacks: ATTACKS,
    matrix
  };
  await writeFile(path.join(outputDir, "attack-matrix.json"), `${JSON.stringify(report, null, 2)}\n`, "utf8");
  await writeFile(path.join(outputDir, "attack-matrix.csv"), toCsv(rows), "utf8");
  await writeFile(path.join(outputDir, "attack-matrix.md"), toMarkdown(configs, matrix), "utf8");
  console.log(`\n${toMarkdown(configs, matrix)}`);
  return report;
}

if (path.resolve(process.argv[1] ?? "") === fileURLToPath(import.meta.url)) {
  const requested = process.argv.slice(2).filter((value) => /^c\d$/i.test(value));
  const outArg = process.argv.find((value) => value.startsWith("--out="));
  runAttackMatrix(requested.length ? requested : ALL_CONFIGS, outArg ? { outputDir: path.resolve(outArg.slice(6)) } : {}).catch((error) => {
    console.error(error);
    process.exitCode = 1;
  });
}
