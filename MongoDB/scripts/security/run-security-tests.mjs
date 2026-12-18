import { execFile } from "node:child_process";
import { promisify } from "node:util";
import { mkdir, writeFile } from "node:fs/promises";
import { fileURLToPath } from "node:url";
import path from "node:path";
import { Binary, MongoClient, ObjectId } from "mongodb";
import { connectionSettings, containerName, envRequired, normalizeConfig, projectName, rootDir } from "../lib/config.mjs";
import { createClientEncryption } from "../lib/encryption.mjs";
import { safeEmployeeLookup } from "../lib/input-guard.mjs";
import { hashIdentifier, logSecurityEvent, readSecurityEvents } from "../lib/security-logger.mjs";

const execFileAsync = promisify(execFile);

function scrub(value) {
  let text = String(value ?? "");
  for (const name of Object.keys(process.env).filter((key) => /PASSWORD|SECRET|TOKEN|KEY/.test(key))) {
    const secret = process.env[name];
    if (secret && secret.length >= 6) text = text.replaceAll(secret, "[REDACTED]");
  }
  return text.slice(0, 1000);
}

async function withClient(settings, callback) {
  const client = new MongoClient(settings.uri, settings.options);
  try {
    await client.connect();
    return await callback(client);
  } finally {
    await client.close();
  }
}

async function expectDenied(settings, operation) {
  try {
    await withClient(settings, operation);
    return { pass: false, actual: "Operation unexpectedly succeeded.", message: "Expected the server to reject the operation." };
  } catch (error) {
    return { pass: true, actual: "Rejected", message: scrub(error.message) };
  }
}

function csv(rows) {
  const headers = ["testId", "expected", "actual", "status", "timestamp", "message", "evidence"];
  const escape = (value) => {
    const text = String(value ?? "");
    return /[",\r\n]/.test(text) ? `"${text.replaceAll('"', '""')}"` : text;
  };
  return `${headers.join(",")}\n${rows.map((row) => headers.map((header) => escape(row[header])).join(",")).join("\n")}\n`;
}

export async function runSecurityTests(configInput = "C4") {
  const config = normalizeConfig(configInput);
  if (!["C4", "C5"].includes(config)) throw new Error("The complete SEC01-SEC15 suite targets C4 (or the hardened C5) because it must verify both required TLS and field encryption.");
  const hardened = config === "C5";
  const testStartedAt = new Date();
  const results = [];

  async function test(testId, expected, operation) {
    const timestamp = new Date().toISOString();
    let outcome;
    try {
      outcome = await operation();
    } catch (error) {
      outcome = { pass: false, actual: "Unhandled test error", message: scrub(error.stack ?? error.message) };
    }
    const result = {
      testId,
      expected,
      actual: outcome.actual,
      status: outcome.pass ? "PASS" : "FAIL",
      timestamp,
      message: scrub(outcome.message),
      evidence: scrub(outcome.evidence ?? "")
    };
    results.push(result);
    await logSecurityEvent({ user: "security-test-runner", role: "lab-test", operation: testId, resource: "mongodb-security-lab", status: result.status, reason: result.message });
    console.log(`${testId}: ${result.status} - ${result.actual}`);
  }

  const app = connectionSettings(config, "app");
  const root = connectionSettings(config, "root");
  const hrStaff = connectionSettings(config, "hr_staff");
  const auditor = connectionSettings(config, "auditor");

  await test("SEC01", "Unauthenticated database read is rejected", async () => {
    const settings = connectionSettings(config, "none");
    return expectDenied(settings, (client) => client.db("secure_hr_db").collection("employees").findOne({}));
  });

  await test("SEC02", "Wrong username/password is rejected", async () => {
    const wrongUri = `mongodb://${encodeURIComponent(envRequired("MONGO_APP_USERNAME"))}:${encodeURIComponent("definitely-wrong-password")}@${app.host}:${app.port}/?directConnection=true&authSource=secure_hr_db&authMechanism=SCRAM-SHA-256&tls=true`;
    return expectDenied({ ...app, uri: wrongUri }, (client) => client.db("secure_hr_db").collection("employees").findOne({}));
  });

  await test("SEC03", "Valid application credential authenticates", async () => {
    const count = await withClient(app, (client) => client.db("secure_hr_db").collection("employees").countDocuments({}));
    return { pass: count > 0, actual: `Authenticated; employee count=${count}`, message: "SCRAM-SHA-256 application credential accepted." };
  });

  await test("SEC04", hardened ? "hr_staff can read the employees_directory view" : "hr_staff can read employees", async () => {
    const document = await withClient(hrStaff, (client) => client.db("secure_hr_db").collection(hardened ? "employees_directory" : "employees").findOne({}, { projection: { employeeCode: 1 } }));
    return { pass: Boolean(document), actual: document ? "Allowed" : "No document returned", message: "Collection-level find privilege evaluated." };
  });

  await test("SEC05", "hr_staff cannot read salaries", () => expectDenied(hrStaff, (client) => client.db("secure_hr_db").collection("salaries").findOne({})));
  await test("SEC06", "auditor cannot insert employees", () => expectDenied(auditor, (client) => client.db("secure_hr_db").collection("employees").insertOne({ _id: new ObjectId(), employeeCode: "SEC06-NO-WRITE" })));
  await test("SEC07", "auditor cannot update employees", () => expectDenied(auditor, (client) => client.db("secure_hr_db").collection("employees").updateOne({ _id: new ObjectId("ffffffffffffffffffffffff") }, { $set: { benchmarkTag: "SEC07" } })));
  await test("SEC08", "auditor cannot delete employees", () => expectDenied(auditor, (client) => client.db("secure_hr_db").collection("employees").deleteOne({ _id: new ObjectId("ffffffffffffffffffffffff") })));
  await test("SEC09", "application_user cannot drop secure_hr_db", () => expectDenied(app, (client) => client.db("secure_hr_db").dropDatabase()));

  await test("SEC10", "Plaintext connection is rejected by requireTLS", async () => {
    const noTls = connectionSettings(config, "app", { disableTls: true, serverSelectionTimeoutMS: 3000 });
    return expectDenied(noTls, (client) => client.db("secure_hr_db").collection("employees").findOne({}));
  });

  await test("SEC11", "TLS connection with trusted CA and hostname validation succeeds", async () => {
    const document = await withClient(app, (client) => client.db("secure_hr_db").collection("employees").findOne({}));
    return { pass: Boolean(document), actual: document ? "TLS verified and read succeeded" : "No document returned", message: `CA file=${path.relative(rootDir, app.options.tlsCAFile)}; invalid-certificate bypass=false` };
  });

  await test("SEC12", "Direct MongoDB read sees BSON Binary subtype 6 for sensitive fields", async () => {
    const document = await withClient(root, (client) => client.db("secure_hr_db").collection("employees").findOne({ _id: new ObjectId("000000000000000000000001") }));
    const sensitive = [document?.citizenId, document?.salary, document?.bankAccount];
    const encrypted = sensitive.every((value) => value instanceof Binary && value.sub_type === 6);
    return { pass: encrypted, actual: encrypted ? "All three fields are ciphertext (BSON Binary subtype 6)" : "At least one sensitive field was not encrypted", message: "Checked citizenId, salary, and bankAccount without printing values." };
  });

  await test("SEC13", "Authorized application with key decrypts sensitive fields", async () => withClient(app, async (client) => {
    const document = await client.db("secure_hr_db").collection("employees").findOne({ _id: new ObjectId("000000000000000000000001") });
    const clientEncryption = createClientEncryption(client);
    const [citizenId, salary, bankAccount] = await Promise.all([
      clientEncryption.decrypt(document.citizenId),
      clientEncryption.decrypt(document.salary),
      clientEncryption.decrypt(document.bankAccount)
    ]);
    const valid = String(citizenId).startsWith("SYN-CID-") && Number.isFinite(salary) && String(bankAccount).startsWith("SYN-BANK-");
    return { pass: valid, actual: valid ? "Decryption succeeded" : "Decrypted values did not match the synthetic schema", message: "Plaintext was validated in memory and was not logged." };
  }));

  await test("SEC14", "MongoDB host port is loopback-only and Docker network is internal", async () => {
    const { stdout: inspectOutput } = await execFileAsync("docker", ["inspect", containerName(config)], { windowsHide: true });
    const container = JSON.parse(inspectOutput)[0];
    const bindings = container.HostConfig.PortBindings?.["27017/tcp"] ?? [];
    const { stdout: networkOutput } = await execFileAsync("docker", ["network", "inspect", `${projectName(config)}_secure-lab`], { windowsHide: true });
    const network = JSON.parse(networkOutput)[0];
    const loopbackOnly = bindings.length > 0 && bindings.every((binding) => binding.HostIp === "127.0.0.1");
    const pass = loopbackOnly && network.Internal === true;
    return { pass, actual: `Host bindings=${bindings.map((binding) => `${binding.HostIp}:${binding.HostPort}`).join(";")}; internal=${network.Internal}`, message: "Runtime Docker inspection used as evidence." };
  });

  await test("SEC15", "Application security log has required fields and no plaintext secret/identifier", async () => {
    const syntheticSensitive = "SYN-CID-SEC15-PLAINTEXT-MUST-NOT-APPEAR";
    await logSecurityEvent({ user: "application_benchmark", role: "application_user", operation: "read", resource: `employees/id-hash:${hashIdentifier(syntheticSensitive)}`, status: "DENIED", reason: "least-privilege policy" });
    const events = await readSecurityEvents();
    const last = events.at(-1);
    const requiredFields = ["timestamp", "user", "role", "operation", "resource", "status", "reason", "requestId"];
    const serialized = JSON.stringify(last);
    const pass = requiredFields.every((field) => Object.hasOwn(last ?? {}, field)) && !serialized.includes(syntheticSensitive) && !/password|local-master-key|token/i.test(serialized);
    return { pass, actual: pass ? "Structured redacted event found" : "Log schema or redaction check failed", message: `Log path=${path.relative(rootDir, path.join(rootDir, "logs", "security-events.jsonl"))}` };
  });

  if (hardened) {
    const hrManager = connectionSettings(config, "hr_manager");
    const sensitive = ["citizenId", "salary", "bankAccount"];

    await test("SEC16", "hr_staff cannot read the base employees collection (field-level least privilege)", () => expectDenied(hrStaff, (client) => client.db("secure_hr_db").collection("employees").findOne({})));

    await test("SEC17", "employees_directory view never returns citizenId/salary/bankAccount", async () => {
      const documents = await withClient(hrStaff, (client) => client.db("secure_hr_db").collection("employees_directory").find({}).limit(200).toArray());
      const leaked = documents.filter((document) => sensitive.some((field) => Object.hasOwn(document, field))).length;
      return { pass: documents.length === 200 && leaked === 0, actual: `${documents.length} documents checked; ${leaked} contained a sensitive field`, message: "View projection enforced by the server." };
    });

    await test("SEC18", "auditor reads the directory view but not the base collection", async () => {
      const denied = await expectDenied(auditor, (client) => client.db("secure_hr_db").collection("employees").findOne({}));
      const viewDoc = await withClient(auditor, (client) => client.db("secure_hr_db").collection("employees_directory").findOne({}));
      const pass = denied.pass && Boolean(viewDoc);
      return { pass, actual: pass ? "Base denied; view allowed" : "Unexpected auditor privilege", message: denied.message };
    });

    await test("SEC19", "Server-side JavaScript ($where) is rejected (javascriptEnabled=false)", () => expectDenied(app, (client) => client.db("secure_hr_db").collection("employees").find({ $where: "return true" }).limit(1).toArray()));

    await test("SEC20", "$jsonSchema rejects a plaintext salary/citizenId/bankAccount write", () => expectDenied(app, (client) => client.db("secure_hr_db").collection("employees").insertOne({
      employeeCode: "SEC20-PLAINTEXT", fullName: "SEC20", departmentId: "DEP001", email: "sec20@example.invalid",
      citizenId: "SYN-CID-SEC20", salary: 1, bankAccount: "SYN-BANK-SEC20", active: true, createdAt: new Date()
    })));

    await test("SEC21", "hr_manager holding the KMS key can decrypt salary (key vault find granted)", async () => withClient(hrManager, async (client) => {
      const document = await client.db("secure_hr_db").collection("employees").findOne({ _id: new ObjectId("000000000000000000000001") });
      const salary = await createClientEncryption(client).decrypt(document.salary);
      return { pass: Number.isFinite(salary), actual: Number.isFinite(salary) ? "Decryption succeeded" : "Unexpected plaintext type", message: "Value validated in memory and not logged." };
    }));

    await test("SEC22", "NoSQL operator injection payload is rejected by the input guard; legitimate lookup succeeds", async () => withClient(app, async (client) => {
      const employees = client.db("secure_hr_db").collection("employees");
      let injectionRejected = false;
      try {
        await safeEmployeeLookup(employees, JSON.parse('{"code": {"$ne": null}, "email": {"$ne": null}}'));
      } catch (error) {
        injectionRejected = error.name === "InputValidationError";
      }
      const legitimate = await safeEmployeeLookup(employees, { code: "EMP000001", email: "employee000001@example.invalid" });
      const pass = injectionRejected && legitimate?.employeeCode === "EMP000001";
      return { pass, actual: pass ? "Injection rejected; legitimate lookup returned EMP000001" : "Input guard check failed", message: "Application-layer control (OWASP NoSQL injection)." };
    }));
  }

  const summaryDir = hardened ? path.join(rootDir, "benchmark", "extension", "security") : path.join(rootDir, "benchmark", "summary");
  const evidenceDir = hardened ? path.join(rootDir, "benchmark", "extension", "security", config) : path.join(rootDir, "benchmark", "evidence", config, "security");
  const suffix = hardened ? `-${config}` : "";
  await mkdir(summaryDir, { recursive: true });
  await mkdir(evidenceDir, { recursive: true });
  await writeFile(path.join(summaryDir, `security-test-results${suffix}.json`), `${JSON.stringify({ generatedAt: new Date().toISOString(), config, results }, null, 2)}\n`, "utf8");
  await writeFile(path.join(summaryDir, `security-test-results${suffix}.csv`), csv(results), "utf8");
  await writeFile(path.join(evidenceDir, "security-test-evidence.json"), `${JSON.stringify(results, null, 2)}\n`, "utf8");
  // Capture only the security-test window. A full log after a benchmark contains
  // hundreds of thousands of operation lines and can exceed child_process'
  // default 1 MiB buffer without adding relevant SEC01-SEC15 evidence.
  const { stdout = "", stderr = "" } = await execFileAsync(
    "docker",
    ["logs", "--since", testStartedAt.toISOString(), containerName(config)],
    { windowsHide: true, maxBuffer: 16 * 1024 * 1024 }
  );
  await writeFile(path.join(evidenceDir, "mongodb-system.log"), `${stdout}${stderr}`, "utf8");

  const passed = results.filter((result) => result.status === "PASS").length;
  console.log(`Security tests: ${passed}/${results.length} PASS.`);
  return results;
}

if (path.resolve(process.argv[1] ?? "") === fileURLToPath(import.meta.url)) {
  runSecurityTests(process.argv[2] ?? "C4").catch((error) => {
    console.error(error);
    process.exitCode = 1;
  });
}
