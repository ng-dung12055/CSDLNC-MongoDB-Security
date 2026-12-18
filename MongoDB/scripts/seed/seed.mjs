import { createHash } from "node:crypto";
import { mkdir, writeFile } from "node:fs/promises";
import { fileURLToPath } from "node:url";
import path from "node:path";
import { MongoClient } from "mongodb";
import { CONFIGS, connectionSettings, normalizeConfig, rootDir, usesEncryption } from "../lib/config.mjs";
import { createEmployee, mulberry32 } from "../lib/dataset.mjs";
import { encryptEmployeeFields, ensureDataKey } from "../lib/encryption.mjs";

// Fields that the directory view exposes to human roles (hr_staff, auditor) in C5.
// citizenId, salary and bankAccount are deliberately absent.
export const DIRECTORY_FIELDS = Object.freeze(["employeeCode", "fullName", "departmentId", "email", "phone", "active", "createdAt"]);

// C5 guardrail: the server refuses any employee document whose sensitive fields are
// not BSON Binary (i.e. not CSFLE ciphertext). This catches a buggy or malicious
// client that "forgets" to encrypt, which explicit CSFLE alone cannot prevent.
export function employeeValidator() {
  return {
    $jsonSchema: {
      bsonType: "object",
      required: ["employeeCode", "fullName", "departmentId", "email", "citizenId", "salary", "bankAccount", "active", "createdAt"],
      properties: {
        employeeCode: { bsonType: "string", pattern: "^[A-Z0-9-]{3,80}$" },
        fullName: { bsonType: "string", minLength: 1, maxLength: 200 },
        departmentId: { bsonType: "string", pattern: "^DEP[0-9]{3}$" },
        email: { bsonType: "string", pattern: "^[^@\\s]+@[^@\\s]+$" },
        phone: { bsonType: "string", maxLength: 40 },
        citizenId: { bsonType: "binData" },
        salary: { bsonType: "binData" },
        bankAccount: { bsonType: "binData" },
        active: { bsonType: "bool" },
        createdAt: { bsonType: "date" }
      }
    }
  };
}

export async function seedDatabase(configInput, options = {}) {
  const config = normalizeConfig(configInput);
  const size = Number(options.size ?? process.env.DATASET_SIZE ?? 10_000);
  const seed = Number(options.seed ?? process.env.DATASET_SEED ?? 20_260_822);
  const batchSize = Number(options.batchSize ?? process.env.SEED_BATCH_SIZE ?? 500);
  if (!Number.isInteger(size) || size < 1 || size > 1_000_000) throw new Error("DATASET_SIZE must be an integer from 1 to 1,000,000.");

  const settings = connectionSettings(config, "root", { maxPoolSize: 10, serverSelectionTimeoutMS: 15_000 });
  const client = new MongoClient(settings.uri, settings.options);
  const startedAt = new Date().toISOString();
  const started = performance.now();
  const checksum = createHash("sha256");

  try {
    await client.connect();
    await client.db("secure_hr_db").dropDatabase();
    const database = client.db("secure_hr_db");
    const hardened = Boolean(CONFIGS[config].hardened);
    if (hardened) {
      await database.createCollection("employees", { validator: employeeValidator(), validationLevel: "strict", validationAction: "error" });
    }
    const employees = database.collection("employees");

    let encryption;
    if (usesEncryption(config)) encryption = await ensureDataKey(client);

    const random = mulberry32(seed);
    for (let start = 1; start <= size; start += batchSize) {
      const logical = [];
      for (let index = start; index < Math.min(start + batchSize, size + 1); index += 1) {
        const document = createEmployee(index, random);
        checksum.update(JSON.stringify({
          ...document,
          _id: document._id.toHexString(),
          createdAt: document.createdAt.toISOString()
        }));
        logical.push(document);
      }
      const stored = encryption
        ? await Promise.all(logical.map((document) => encryptEmployeeFields(document, encryption.clientEncryption, encryption.keyId)))
        : logical;
      await employees.insertMany(stored, { ordered: true });
    }

    await Promise.all([
      employees.createIndex({ employeeCode: 1 }, { unique: true, name: "ux_employeeCode" }),
      employees.createIndex({ departmentId: 1 }, { name: "ix_departmentId" })
    ]);

    const departments = Array.from({ length: 20 }, (_, index) => ({
      _id: `DEP${String(index + 1).padStart(3, "0")}`,
      code: `DEP${String(index + 1).padStart(3, "0")}`,
      name: `Phong Ban Gia Lap ${String(index + 1).padStart(2, "0")}`
    }));
    await database.collection("departments").insertMany(departments);
    await database.collection("salaries").insertOne({ _id: "ACCESS-CONTROL-SENTINEL", note: "restricted test collection" });
    await database.collection("contracts").insertOne({ _id: "SYN-CONTRACT-0001", employeeCode: "EMP000001", status: "active" });
    await database.collection("confidential_documents").insertOne({ _id: "SYN-CONF-0001", classification: "restricted" });
    await database.createCollection("application_logs");
    await database.createCollection("security_events");
    if (hardened) {
      await database.createCollection("employees_directory", {
        viewOn: "employees",
        pipeline: [{ $project: { _id: 1, ...Object.fromEntries(DIRECTORY_FIELDS.map((field) => [field, 1])) } }]
      });
    }

    const indexes = (await employees.listIndexes().toArray()).map(({ name, key, unique = false }) => ({ name, key, unique }));
    const metadata = {
      config,
      generatedAt: new Date().toISOString(),
      startedAt,
      durationMs: Number((performance.now() - started).toFixed(3)),
      database: "secure_hr_db",
      employeeCount: await employees.countDocuments(),
      datasetSeed: seed,
      logicalDatasetSha256: checksum.digest("hex"),
      sensitiveFields: ["citizenId", "salary", "bankAccount"],
      encryption: usesEncryption(config) ? "Explicit CSFLE randomized" : "none",
      schemaValidation: hardened ? "$jsonSchema strict/error (sensitive fields must be binData)" : "none",
      fieldLevelView: hardened ? "employees_directory" : "none",
      indexes
    };
    const outputDir = options.outputDir ?? path.join(rootDir, "benchmark", "datasets");
    await mkdir(outputDir, { recursive: true });
    await writeFile(path.join(outputDir, `${config}-${size}.json`), `${JSON.stringify(metadata, null, 2)}\n`, "utf8");
    return metadata;
  } finally {
    await client.close();
  }
}

async function main() {
  const config = normalizeConfig(process.argv[2] ?? "C0");
  const metadata = await seedDatabase(config);
  console.log(JSON.stringify(metadata, null, 2));
}

if (path.resolve(process.argv[1] ?? "") === fileURLToPath(import.meta.url)) {
  main().catch((error) => {
    console.error(error);
    process.exitCode = 1;
  });
}

