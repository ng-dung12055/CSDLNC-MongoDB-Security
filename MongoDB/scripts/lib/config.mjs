import { existsSync } from "node:fs";
import { fileURLToPath } from "node:url";
import path from "node:path";
import dotenv from "dotenv";

export const rootDir = path.resolve(path.dirname(fileURLToPath(import.meta.url)), "../..");
export const envPath = path.join(rootDir, ".env");

if (existsSync(envPath)) dotenv.config({ path: envPath, quiet: true });

export const CONFIGS = Object.freeze({
  C0: { auth: false, rbac: false, tls: false, encryption: false },
  C1: { auth: true, rbac: "basic-readWrite", tls: false, encryption: false },
  C2: { auth: true, rbac: "least-privilege", tls: false, encryption: false },
  C3: { auth: true, rbac: "least-privilege", tls: true, encryption: false },
  C4: { auth: true, rbac: "least-privilege", tls: true, encryption: "explicit-csfle" },
  // C5 is the post-study hardened profile. It is NOT part of the original C0-C4
  // benchmark chain; it adds controls that the attack matrix showed were missing:
  // server-side JavaScript disabled, view-based field-level access for human roles,
  // $jsonSchema guardrail that rejects plaintext sensitive fields, TLS >= 1.2.
  C5: { auth: true, rbac: "least-privilege+views", tls: true, encryption: "explicit-csfle", hardened: true }
});

// The original, published C0-C4 benchmark chain. Summary/verify scripts iterate this
// list so the extension profile C5 never changes the main 800-run dataset.
export const MAIN_CONFIGS = Object.freeze(["C0", "C1", "C2", "C3", "C4"]);
export const ALL_CONFIGS = Object.freeze(Object.keys(CONFIGS));

export function usesEncryption(configInput) {
  return Boolean(CONFIGS[normalizeConfig(configInput)].encryption);
}

export function normalizeConfig(value) {
  const config = String(value ?? "").toUpperCase();
  if (!CONFIGS[config]) throw new Error(`Unknown configuration '${value}'. Expected C0, C1, C2, C3, C4 or C5.`);
  return config;
}

export function envRequired(name) {
  const value = process.env[name];
  if (!value || value.startsWith("CHANGE_ME")) {
    throw new Error(`Missing generated environment value ${name}. Run: npm run lab:env`);
  }
  return value;
}

export function connectionSettings(configInput, identity = "app", overrides = {}) {
  const config = normalizeConfig(configInput);
  const features = CONFIGS[config];
  const host = overrides.host ?? process.env.MONGO_HOST ?? "127.0.0.1";
  const port = Number(overrides.port ?? process.env.MONGO_HOST_PORT ?? 27017);
  let credentials = "";
  let authSource;

  if (features.auth && identity !== "none") {
    const identityMap = {
      root: ["MONGO_INITDB_ROOT_USERNAME", "MONGO_INITDB_ROOT_PASSWORD", "admin"],
      app: ["MONGO_APP_USERNAME", "MONGO_APP_PASSWORD", "secure_hr_db"],
      hr_manager: [null, "MONGO_HR_MANAGER_PASSWORD", "secure_hr_db", "hr_manager"],
      hr_staff: [null, "MONGO_HR_STAFF_PASSWORD", "secure_hr_db", "hr_staff"],
      auditor: [null, "MONGO_AUDITOR_PASSWORD", "secure_hr_db", "auditor"],
      system_admin: [null, "MONGO_SYSTEM_ADMIN_PASSWORD", "secure_hr_db", "system_admin"]
    };
    const selected = identityMap[identity];
    if (!selected) throw new Error(`Unknown identity '${identity}'.`);
    const username = selected[3] ?? envRequired(selected[0]);
    const password = envRequired(selected[1]);
    authSource = selected[2];
    credentials = `${encodeURIComponent(username)}:${encodeURIComponent(password)}@`;
  }

  const query = new URLSearchParams({ directConnection: "true" });
  if (authSource) query.set("authSource", authSource);
  if (features.auth && identity !== "none") query.set("authMechanism", "SCRAM-SHA-256");
  if (features.tls && !overrides.disableTls) query.set("tls", "true");

  const uri = `mongodb://${credentials}${host}:${port}/?${query}`;
  const options = {
    serverSelectionTimeoutMS: overrides.serverSelectionTimeoutMS ?? 5000,
    connectTimeoutMS: overrides.connectTimeoutMS ?? 5000,
    maxPoolSize: overrides.maxPoolSize ?? 20,
    minPoolSize: 0,
    retryWrites: false
  };

  if (features.tls && !overrides.disableTls) {
    options.tls = true;
    options.tlsCAFile = path.join(rootDir, "certs", "generated", "ca.crt");
  }

  return { config, features, uri, options, host, port, authSource };
}

export function composeFile(configInput) {
  const config = normalizeConfig(configInput).toLowerCase();
  return path.join(rootDir, "docker", config, "compose.yml");
}

export function containerName(configInput) {
  return `mongodb-security-${normalizeConfig(configInput).toLowerCase()}`;
}

export function projectName(configInput) {
  return `mongodb-security-${normalizeConfig(configInput).toLowerCase()}`;
}

