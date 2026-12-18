/**
 * Live demo for the defence: runs the same attacks against one or more
 * configurations and prints, in Vietnamese, what the attacker saw.
 *
 * Usage:
 *   node scripts/demo.mjs                 # C3 rồi C5 (mặc định)
 *   node scripts/demo.mjs C0 C3 C5        # chọn cấu hình
 *   node scripts/demo.mjs C5 --reuse      # dùng container đang chạy, không dựng lại
 *   node scripts/demo.mjs C3 C5 --auto    # không dừng chờ Enter
 *   node scripts/demo.mjs C5 --reuse --only=A5,A6   # chỉ chạy một số tấn công
 *
 * Unlike run-attack-matrix.mjs this script writes nothing under benchmark/:
 * dataset metadata goes to logs/demo/ so the report's evidence stays untouched.
 */
import { execFile, spawnSync } from "node:child_process";
import { createInterface } from "node:readline/promises";
import { promisify } from "node:util";
import path from "node:path";
import { Binary, MongoClient } from "mongodb";
import { ALL_CONFIGS, CONFIGS, composeFile, connectionSettings, normalizeConfig, projectName, rootDir } from "./lib/config.mjs";
import { employeeObjectId } from "./lib/dataset.mjs";
import { createClientEncryption } from "./lib/encryption.mjs";
import { safeEmployeeLookup, vulnerableEmployeeLookup } from "./lib/input-guard.mjs";
import { assertDockerReady, configStatus } from "./lab.mjs";
import { ensureLabEnv } from "./setup-env.mjs";
import { ensureLabCertificates } from "./certs/generate-certs.mjs";

ensureLabEnv();
ensureLabCertificates();
import { seedDatabase } from "./seed/seed.mjs";
import { looksLikeTls, startSniffingProxy } from "./security/lib/sniffing-proxy.mjs";

const execFileAsync = promisify(execFile);
const MONGO_IMAGE = "mongo:8.0.13-noble";
const EMP1 = employeeObjectId(1);
const MARKERS = { citizenId: "SYN-CID-00000001", bankAccount: "SYN-BANK-0000000001", fullName: "Nhan Vien Gia Lap 000001" };

const args = process.argv.slice(2);
const AUTO = args.includes("--auto");
const REUSE = args.includes("--reuse");
const onlyArg = args.find((a) => a.startsWith("--only="));
const ONLY = onlyArg ? new Set(onlyArg.slice("--only=".length).toUpperCase().split(",")) : null;
const configs = args.filter((a) => !a.startsWith("--")).map(normalizeConfig);
if (configs.length === 0) configs.push("C3", "C5");

// ---------------------------------------------------------------- output helpers
const C = { red: "\x1b[31m", green: "\x1b[32m", yellow: "\x1b[33m", cyan: "\x1b[36m", gray: "\x1b[90m", bold: "\x1b[1m", reset: "\x1b[0m" };
const paint = (color, text) => `${C[color]}${text}${C.reset}`;
const line = (char = "─") => console.log(paint("gray", char.repeat(78)));

const DESCRIPTIONS = {
  C0: "Không có bảo mật (baseline)",
  C1: "Có mật khẩu (SCRAM-SHA-256), quyền readWrite rộng",
  C2: "Mật khẩu + phân quyền tối thiểu (RBAC)",
  C3: "Mật khẩu + RBAC + mã hóa đường truyền TLS",
  C4: "C3 + mã hóa 3 trường nhạy cảm phía client (CSFLE)",
  C5: "C4 + tắt JavaScript server, view ẩn cột nhạy cảm, $jsonSchema, lọc đầu vào"
};

let rl;
async function pause(message = "Nhấn Enter để tiếp tục...") {
  if (AUTO) return;
  rl ??= createInterface({ input: process.stdin, output: process.stdout });
  await rl.question(paint("gray", `  ${message}`));
}

function show(value) {
  if (value instanceof Binary) {
    const hex = Buffer.from(value.buffer).toString("hex");
    return paint("cyan", `Binary(subtype ${value.sub_type}) ${hex.slice(0, 24)}… [${value.buffer.length} byte, đã mã hóa]`);
  }
  if (value === undefined) return paint("gray", "(không có trường này)");
  return paint("red", JSON.stringify(value));
}

function verdict(succeeded, control) {
  if (succeeded) console.log(`  ${paint("red", paint("bold", "✗ TẤN CÔNG THÀNH CÔNG"))}`);
  else console.log(`  ${paint("green", paint("bold", "✓ BỊ CHẶN"))}  ${paint("gray", `bởi: ${control}`)}`);
  return succeeded;
}

function short(error) {
  return String(error?.message ?? error).replace(/\s+/g, " ").slice(0, 160);
}

async function attempt(callback) {
  try {
    return { ok: true, value: await callback() };
  } catch (error) {
    return { ok: false, error: short(error) };
  }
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

const isCipher = (v) => v instanceof Binary && v.sub_type === 6;

// ---------------------------------------------------------------- attacks
function attacks(config) {
  const features = CONFIGS[config];
  const root = connectionSettings(config, "root");
  const app = connectionSettings(config, "app");
  const staffPersona = config === "C0" ? "none" : config === "C1" ? "app" : "hr_staff";

  return [
    {
      id: "A1", title: "Kẻ lạ vào database không cần mật khẩu",
      how: "Kết nối không có username/password rồi đọc hồ sơ nhân viên số 1.",
      async run() {
        const r = await attempt(() => withClient(connectionSettings(config, "none"), (c) => c.db("secure_hr_db").collection("employees").findOne({ _id: EMP1 })));
        if (r.ok && r.value) {
          console.log(`  Đọc được: ${r.value.fullName}, lương = ${show(r.value.salary)}`);
          return verdict(true);
        }
        console.log(`  Server trả lời: ${paint("yellow", r.error ?? "không có dữ liệu")}`);
        return verdict(false, "Authentication (SCRAM-SHA-256)");
      }
    },
    {
      id: "A2", title: "Tài khoản ứng dụng bị chiếm dùng để xóa dữ liệu",
      how: "Dùng tài khoản của ứng dụng thử drop một collection (collection mồi, không phải dữ liệu thật).",
      async run() {
        await withClient(root, (c) => c.db("secure_hr_db").collection("demo_canary").insertOne({ at: new Date() }));
        const drop = await attempt(() => withClient(app, (c) => c.db("secure_hr_db").collection("demo_canary").drop()));
        await withClient(root, (c) => c.db("secure_hr_db").collection("demo_canary").drop()).catch(() => {});
        if (drop.ok) {
          console.log("  Lệnh drop collection chạy thành công bằng tài khoản ứng dụng.");
          return verdict(true);
        }
        console.log(`  Server trả lời: ${paint("yellow", drop.error)}`);
        return verdict(false, "Least-privilege custom role");
      }
    },
    {
      id: "A3", title: "Nhân viên nhân sự (quyền thấp) xem lương người khác",
      how: `Đăng nhập bằng ${staffPersona === "hr_staff" ? "hr_staff" : staffPersona === "app" ? "tài khoản dùng chung" : "không mật khẩu"}, đọc citizenId/salary/bankAccount.`,
      async run() {
        const r = await attempt(() => withClient(connectionSettings(config, staffPersona), async (client) => {
          const db = client.db("secure_hr_db");
          const base = await attempt(() => db.collection("employees").findOne({ _id: EMP1 }));
          if (base.ok) return { base: base.value };
          const view = await attempt(() => db.collection("employees_directory").findOne({ _id: EMP1 }));
          return { baseError: base.error, view: view.ok ? view.value : null };
        }));
        if (!r.ok) {
          console.log(`  Server trả lời: ${paint("yellow", r.error)}`);
          return verdict(false, "Authentication");
        }
        if (r.value.base) {
          const d = r.value.base;
          console.log(`  citizenId   = ${show(d.citizenId)}`);
          console.log(`  salary      = ${show(d.salary)}`);
          console.log(`  bankAccount = ${show(d.bankAccount)}`);
          if (!isCipher(d.salary)) return verdict(true);
          console.log(paint("gray", "  → Đọc được document nhưng 3 trường chỉ là ciphertext, hr_staff không có quyền đọc key vault."));
          return verdict(false, "CSFLE + RBAC trên key vault");
        }
        console.log(`  Đọc bảng gốc employees: ${paint("yellow", r.value.baseError)}`);
        console.log(`  Đọc view employees_directory: các cột = ${paint("cyan", Object.keys(r.value.view ?? {}).join(", "))}`);
        return verdict(false, "RBAC + view employees_directory");
      }
    },
    {
      id: "A4", title: "Nghe lén đường truyền giữa ứng dụng và database",
      how: "Đặt một proxy ở giữa, chép lại mọi byte đi qua, tìm CCCD/số tài khoản trong gói tin.",
      async run() {
        const proxy = await startSniffingProxy({ targetHost: app.host, targetPort: app.port });
        await attempt(() => withClient(connectionSettings(config, "app", { port: proxy.port }), (c) => c.db("secure_hr_db").collection("employees").findOne({ _id: EMP1 })));
        await new Promise((resolve) => setTimeout(resolve, 100));
        const { clientToServer, serverToClient } = proxy.captured();
        await proxy.stop();
        const wire = Buffer.concat([clientToServer, serverToClient]);
        const seen = Object.entries(MARKERS).filter(([, m]) => wire.includes(Buffer.from(m, "utf8"))).map(([k]) => k);
        console.log(`  Chụp được ${wire.length} byte; bắt tay TLS: ${looksLikeTls(clientToServer) ? paint("cyan", "có") : paint("red", "không")}`);
        if (seen.length) {
          const at = wire.indexOf(Buffer.from(MARKERS.citizenId, "utf8"));
          const snippet = wire.subarray(Math.max(0, at - 8), at + 40).toString("latin1").replace(/[^\x20-\x7e]/g, ".");
          console.log(`  Trong gói tin thấy nguyên văn: ${paint("red", seen.join(", "))}`);
          console.log(`  Trích gói tin: ${paint("red", snippet)}`);
          return verdict(true);
        }
        console.log("  Không tìm thấy chuỗi dữ liệu nào: toàn bộ là bản ghi TLS đã mã hóa.");
        return verdict(false, "TLS (requireTLS)");
      }
    },
    {
      id: "A5", title: "Quản trị viên (root/DBA) hoặc server bị chiếm đọc dữ liệu nhạy cảm",
      how: "Đăng nhập bằng root, đọc thẳng document trong database.",
      async run() {
        const d = await withClient(root, (c) => c.db("secure_hr_db").collection("employees").findOne({ _id: EMP1 }));
        console.log(`  fullName    = ${paint("yellow", JSON.stringify(d.fullName))} ${paint("gray", "(không thuộc phạm vi mã hóa)")}`);
        console.log(`  citizenId   = ${show(d.citizenId)}`);
        console.log(`  salary      = ${show(d.salary)}`);
        console.log(`  bankAccount = ${show(d.bankAccount)}`);
        if (!isCipher(d.salary)) return verdict(true);
        if (features.encryption) {
          const plain = await withClient(app, async (c) => createClientEncryption(c).decrypt(d.salary));
          console.log(`  ${paint("gray", "Đối chứng: ứng dụng hợp lệ có khóa KMS giải mã được salary =")} ${paint("green", plain)}`);
        }
        return verdict(false, "Explicit CSFLE");
      }
    },
    {
      id: "A6", title: "Trộm ổ đĩa / file backup rồi mở bằng mongod --noauth",
      how: "Sao chép volume dữ liệu sang một container khác, chạy mongod KHÔNG bật xác thực, đọc dữ liệu.",
      async run() {
        const volume = `${projectName(config)}_mongodb-data`;
        console.log(paint("gray", "  (đang sao chép volume và khởi động mongod --noauth, mất khoảng 10–20 giây...)"));
        await withClient(root, (c) => c.db("admin").command({ fsync: 1, lock: true }));
        let stolen;
        try {
          const js = [
            "const d = db.getSiblingDB(\"secure_hr_db\").employees.findOne({employeeCode: \"EMP000001\"});",
            "const s = (v) => (v && v.sub_type !== undefined) ? \"Binary(subtype \" + v.sub_type + \")\" : JSON.stringify(v);",
            "print(JSON.stringify({citizenId: s(d.citizenId), salary: s(d.salary), bankAccount: s(d.bankAccount)}));"
          ].join(" ");
          const script = `cp -a /src /tmp/stolen && rm -f /tmp/stolen/mongod.lock && mongod --dbpath /tmp/stolen --port 28017 --bind_ip 127.0.0.1 --fork --logpath /tmp/mongod.log >/dev/null && mongosh --quiet --port 28017 --eval '${js}'`;
          const { stdout } = await execFileAsync("docker", ["run", "--rm", "-v", `${volume}:/src:ro`, MONGO_IMAGE, "bash", "-c", script], { windowsHide: true, maxBuffer: 4 * 1024 * 1024 });
          stolen = JSON.parse(stdout.trim().split(/\r?\n/).at(-1));
        } finally {
          await withClient(root, (c) => c.db("admin").command({ fsyncUnlock: 1 }));
        }
        for (const [k, v] of Object.entries(stolen)) {
          console.log(`  ${k.padEnd(11)} = ${v.startsWith("Binary(subtype 6") ? paint("cyan", `${v} [đã mã hóa]`) : paint("red", v)}`);
        }
        const leaked = Object.values(stolen).some((v) => !v.startsWith("Binary(subtype 6"));
        if (leaked) console.log(paint("gray", "  → Mật khẩu và RBAC chỉ bảo vệ đường vào qua mongod, không bảo vệ file trên đĩa."));
        return leaked ? verdict(true) : verdict(false, "Explicit CSFLE");
      }
    },
    {
      id: "A7", title: "Chèn JavaScript chạy trên server ($where)",
      how: "Tài khoản ứng dụng gửi truy vấn có $where chứa mã JavaScript.",
      async run() {
        const r = await attempt(() => withClient(app, (c) => c.db("secure_hr_db").collection("employees").find({ $where: "return this.active === true" }).limit(1).toArray()));
        if (r.ok && r.value.length) {
          console.log("  Server đã thực thi đoạn JavaScript do client gửi lên.");
          return verdict(true);
        }
        console.log(`  Server trả lời: ${paint("yellow", r.error ?? "không có dữ liệu")}`);
        return verdict(false, "security.javascriptEnabled = false");
      }
    },
    {
      id: "A8", title: "NoSQL injection qua API đăng nhập/tra cứu",
      how: 'Gửi {"code": {"$ne": null}, "email": {"$ne": null}} thay vì mã nhân viên thật.',
      async run() {
        const body = JSON.parse('{"code": {"$ne": null}, "email": {"$ne": null}}');
        const handler = features.hardened ? safeEmployeeLookup : vulnerableEmployeeLookup;
        console.log(`  Ứng dụng dùng hàm: ${paint("yellow", handler.name)}`);
        const r = await attempt(() => withClient(app, (c) => handler(c.db("secure_hr_db").collection("employees"), body)));
        if (r.ok && r.value) {
          console.log(`  Không biết mã nhân viên nào mà vẫn lấy được hồ sơ ${paint("red", r.value.employeeCode)}.`);
          return verdict(true);
        }
        console.log(`  Ứng dụng từ chối: ${paint("yellow", r.error)}`);
        const ok = await withClient(app, (c) => safeEmployeeLookup(c.db("secure_hr_db").collection("employees"), { code: "EMP000001", email: "employee000001@example.invalid" }));
        console.log(`  ${paint("gray", "Đối chứng: tra cứu hợp lệ vẫn trả về")} ${paint("green", ok?.employeeCode)}`);
        return verdict(false, "Input validation tầng ứng dụng");
      }
    },
    {
      id: "A9", title: "Ứng dụng lỗi ghi lương dạng rõ, bỏ qua mã hóa",
      how: "Insert một nhân viên có salary = 99.000.000 dạng số thường, không mã hóa.",
      async run() {
        const doc = { employeeCode: "DEMO-A9", fullName: "Demo A9", departmentId: "DEP001", email: "demo-a9@example.invalid",
          citizenId: "SYN-CID-DEMO", salary: 99_000_000, bankAccount: "SYN-BANK-DEMO", active: true, createdAt: new Date() };
        const r = await attempt(() => withClient(app, (c) => c.db("secure_hr_db").collection("employees").insertOne(doc)));
        await withClient(root, (c) => c.db("secure_hr_db").collection("employees").deleteOne({ employeeCode: "DEMO-A9" })).catch(() => {});
        if (r.ok) {
          console.log("  Server chấp nhận lương dạng rõ, nằm luôn trên đĩa và trong backup.");
          return verdict(true);
        }
        console.log(`  Server trả lời: ${paint("yellow", r.error)}`);
        return verdict(false, "$jsonSchema (bsonType: binData)");
      }
    }
  ];
}

// ---------------------------------------------------------------- main
/** Same steps as lab.mjs startConfig (stop others, fresh volume, up --wait) without Docker's progress log. */
function quietStart(config) {
  assertDockerReady();
  const compose = (cfg, ...rest) => {
    const r = spawnSync("docker", ["compose", "-f", composeFile(cfg), "-p", projectName(cfg), ...rest], { cwd: rootDir, encoding: "utf8", stdio: "pipe" });
    return r;
  };
  for (const other of ALL_CONFIGS) if (other !== config) compose(other, "down", "--remove-orphans");
  compose(config, "down", "--remove-orphans", "--volumes");
  const up = compose(config, "up", "-d", "--wait");
  if (up.status !== 0) throw new Error(`Không dựng được ${config}: ${up.stderr}`);
}

async function prepare(config) {
  const running = !configStatus(config).trim() ? false : configStatus(config).includes('"healthy"');
  if (REUSE && running) {
    console.log(paint("gray", `  Dùng container ${config} đang chạy (bỏ qua dựng lại).`));
    return;
  }
  console.log(paint("gray", `  Đang dựng container ${config} mới và nạp 10.000 nhân viên giả lập (khoảng 15–60 giây)...`));
  quietStart(config);
  await seedDatabase(config, { outputDir: path.join(rootDir, "logs", "demo") });
  console.log(paint("gray", `  ${config} đã sẵn sàng tại 127.0.0.1:${process.env.MONGO_HOST_PORT ?? 27017}.`));
}

async function main() {
  const scoreboard = {};
  for (const config of configs) {
    console.log();
    line("═");
    console.log(paint("bold", `  CẤU HÌNH ${config}: ${DESCRIPTIONS[config]}`));
    line("═");
    await prepare(config);
    await pause(`Sẵn sàng tấn công ${config}. Nhấn Enter...`);
    const results = {};
    for (const attack of attacks(config).filter((a) => !ONLY || ONLY.has(a.id))) {
      console.log();
      console.log(paint("bold", `[${attack.id}] ${attack.title}`));
      console.log(paint("gray", `  Cách làm: ${attack.how}`));
      try {
        results[attack.id] = await attack.run();
      } catch (error) {
        console.log(paint("yellow", `  Lỗi khi chạy demo: ${short(error)}`));
        results[attack.id] = null;
      }
      await pause();
    }
    scoreboard[config] = results;
    const blocked = Object.values(results).filter((v) => v === false).length;
    console.log();
    console.log(paint("bold", `  ${config}: chặn được ${blocked}/${Object.keys(results).length} tấn công`));
  }

  if (configs.length > 1 && !ONLY) {
    console.log();
    line("═");
    console.log(paint("bold", "  TỔNG KẾT  (✓ = bị chặn, ✗ = tấn công thành công)"));
    line("═");
    console.log(`  ${"".padEnd(6)}${configs.map((c) => c.padEnd(6)).join("")}`);
    for (const id of ["A1", "A2", "A3", "A4", "A5", "A6", "A7", "A8", "A9"]) {
      const cells = configs.map((c) => {
        const v = scoreboard[c][id];
        return (v === false ? paint("green", "✓") : v === true ? paint("red", "✗") : paint("yellow", "?")) + "     ";
      });
      console.log(`  ${id.padEnd(6)}${cells.join("")}`);
    }
    console.log(`  ${"Chặn".padEnd(6)}${configs.map((c) => `${Object.values(scoreboard[c]).filter((v) => v === false).length}/9`.padEnd(6)).join("")}`);
  }
  rl?.close();
}

main().catch((error) => {
  console.error(error);
  rl?.close();
  process.exitCode = 1;
});
