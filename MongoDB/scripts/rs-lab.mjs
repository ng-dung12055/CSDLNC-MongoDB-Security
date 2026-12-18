/**
 * Extension E5 – secured 3-member replica set (rs0).
 *
 *   node scripts/rs-lab.mjs up [--fresh]   start mongo1..3, rs.initiate, create users
 *   node scripts/rs-lab.mjs down           stop and remove volumes
 *
 * Bootstrap uses the localhost exception exactly once (rs.initiate + first user) from
 * inside mongo1; afterwards every connection must authenticate. Members authenticate to
 * each other with the shared keyFile and talk over TLS (requireTLS).
 */
import { spawnSync } from "node:child_process";
import { fileURLToPath } from "node:url";
import path from "node:path";
import { MongoClient } from "mongodb";
import { envRequired, rootDir } from "./lib/config.mjs";
import { ensureLabEnv } from "./setup-env.mjs";
import { ensureReplicaSetMaterial } from "./certs/generate-certs.mjs";
import { stopAll } from "./lab.mjs";

const compose = path.join(rootDir, "docker", "rs", "compose.yml");
const project = "mongodb-security-rs";
export const RS_PORTS = [1, 2, 3].map((i) => Number(process.env[`RS_HOST_PORT_${i}`] ?? 27036 + i));

function run(args, { capture = false, allowFailure = false, input } = {}) {
  const result = spawnSync("docker", args, { cwd: rootDir, encoding: "utf8", stdio: capture ? "pipe" : ["pipe", "inherit", "inherit"], input });
  if (result.status !== 0 && !allowFailure) throw new Error(`docker ${args.join(" ")} failed: ${result.stderr ?? ""}`);
  return result;
}

function mongosh(container, script, env = {}) {
  const args = ["exec"];
  for (const [key, value] of Object.entries(env)) args.push("-e", `${key}=${value}`);
  args.push(container, "mongosh", "--quiet", "--tls", "--tlsCAFile", "/etc/mongodb/tls/ca.crt", "--host", "localhost", "--eval", script);
  return run(args, { capture: true }).stdout.trim();
}

/** Settings for a direct connection to one member from the host. */
export function rsSettings(member = 0, identity = "root", { maxPoolSize = 20 } = {}) {
  const query = new URLSearchParams({ directConnection: "true", tls: "true" });
  let credentials = "";
  if (identity === "root") {
    credentials = `${encodeURIComponent(envRequired("MONGO_INITDB_ROOT_USERNAME"))}:${encodeURIComponent(envRequired("MONGO_INITDB_ROOT_PASSWORD"))}@`;
    query.set("authSource", "admin");
  } else if (identity === "app") {
    credentials = `${encodeURIComponent(envRequired("MONGO_APP_USERNAME"))}:${encodeURIComponent(envRequired("MONGO_APP_PASSWORD"))}@`;
    query.set("authSource", "admin");
  }
  return {
    uri: `mongodb://${credentials}127.0.0.1:${RS_PORTS[member]}/?${query}`,
    options: { tls: true, tlsCAFile: path.join(rootDir, "certs", "generated", "ca.crt"), serverSelectionTimeoutMS: 10_000, maxPoolSize, retryWrites: false }
  };
}

export async function startReplicaSet({ fresh = true } = {}) {
  ensureLabEnv();
  ensureReplicaSetMaterial();
  stopAll({ volumes: true });
  if (fresh) run(["compose", "-f", compose, "-p", project, "down", "--volumes", "--remove-orphans"], { allowFailure: true });
  run(["compose", "-f", compose, "-p", project, "up", "-d", "--wait"]);

  const status = mongosh("mongo1", "try { rs.status().ok } catch (e) { e.codeName }");
  if (status !== "1") {
    mongosh("mongo1", "rs.initiate({ _id: 'rs0', members: [ { _id: 0, host: 'mongo1:27017', priority: 2 }, { _id: 1, host: 'mongo2:27017', priority: 1 }, { _id: 2, host: 'mongo3:27017', priority: 1 } ] }).ok");
  }
  // wait for mongo1 to become primary (localhost exception still open: no users yet)
  for (let i = 0; i < 60; i += 1) {
    if (mongosh("mongo1", "db.hello().isWritablePrimary") === "true") break;
    await new Promise((resolve) => setTimeout(resolve, 1000));
  }
  mongosh("mongo1", "db.getSiblingDB('admin').createUser({ user: process.env.RU, pwd: process.env.RP, roles: ['root'] }).ok",
    { RU: envRequired("MONGO_INITDB_ROOT_USERNAME"), RP: envRequired("MONGO_INITDB_ROOT_PASSWORD") });

  const settings = rsSettings(0, "root");
  const client = new MongoClient(settings.uri, settings.options);
  try {
    await client.connect();
    const admin = client.db("admin");
    await admin.command({
      createRole: "qe_application",
      privileges: [
        { resource: { db: "crypto_rs", collection: "" }, actions: ["find", "insert", "update", "remove", "listCollections", "listIndexes"] },
        { resource: { db: "encryption", collection: "__keyVault" }, actions: ["find"] }
      ],
      roles: []
    });
    await admin.command({ createUser: envRequired("MONGO_APP_USERNAME"), pwd: envRequired("MONGO_APP_PASSWORD"), roles: [{ role: "qe_application", db: "admin" }], mechanisms: ["SCRAM-SHA-256"] });
    // wait until both secondaries are SECONDARY
    for (let i = 0; i < 60; i += 1) {
      const rs = await admin.command({ replSetGetStatus: 1 });
      if (rs.members.filter((m) => m.stateStr === "SECONDARY").length === 2) return rs;
      await new Promise((resolve) => setTimeout(resolve, 1000));
    }
    throw new Error("Secondaries did not reach SECONDARY state.");
  } finally {
    await client.close();
  }
}

export function stopReplicaSet() {
  run(["compose", "-f", compose, "-p", project, "down", "--volumes", "--remove-orphans"], { allowFailure: true });
}

if (path.resolve(process.argv[1] ?? "") === fileURLToPath(import.meta.url)) {
  const action = process.argv[2] ?? "up";
  (action === "down" ? Promise.resolve(stopReplicaSet()) : startReplicaSet()).then((rs) => {
    if (rs?.members) console.log(rs.members.map((m) => `${m.name} ${m.stateStr}`).join("\n"));
  }).catch((error) => {
    console.error(error);
    process.exitCode = 1;
  });
}
