import { randomBytes } from "node:crypto";
import { existsSync, readFileSync, writeFileSync } from "node:fs";
import { fileURLToPath } from "node:url";
import path from "node:path";

const rootDir = path.resolve(path.dirname(fileURLToPath(import.meta.url)), "..");
const examplePath = path.join(rootDir, ".env.example");
const envPath = path.join(rootDir, ".env");

const secretVariables = [
  "MONGO_INITDB_ROOT_PASSWORD",
  "MONGO_APP_PASSWORD",
  "MONGO_HR_MANAGER_PASSWORD",
  "MONGO_HR_STAFF_PASSWORD",
  "MONGO_AUDITOR_PASSWORD",
  "MONGO_SYSTEM_ADMIN_PASSWORD"
];

export function ensureLabEnv({ force = false } = {}) {
  if (existsSync(envPath) && !force) {
    return { path: envPath, created: false };
  }

  let content = readFileSync(examplePath, "utf8");
  for (const name of secretVariables) {
    const generated = randomBytes(24).toString("base64url");
    const line = new RegExp(`^${name}=.*$`, "m");
    content = content.replace(line, `${name}=${generated}`);
  }

  writeFileSync(envPath, content, { encoding: "utf8", mode: 0o600 });
  return { path: envPath, created: true };
}

if (path.resolve(process.argv[1] ?? "") === fileURLToPath(import.meta.url)) {
  const force = process.argv.includes("--force");
  const result = ensureLabEnv({ force });
  console.log(result.created ? `Created ${result.path}` : `${result.path} already exists; unchanged.`);
}

