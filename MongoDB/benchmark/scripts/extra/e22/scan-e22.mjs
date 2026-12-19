// E22: the decrypt scan of E16 (scripts/security/scan-decrypt-passthrough.mjs) repeated with two isolated
// client library sets that differ only in mongodb-client-encryption: 7.2.1 (libmongocrypt 1.20.1, the
// version of every earlier run) and 7.2.2 (libmongocrypt 1.20.5, the release that lists the fix for
// CVE-2026-106434). Same server, same day, same inputs. Client-side only: it reads the key vault as
// hr_manager (find) and writes nothing to MongoDB.
//
// The driver is loaded from --lib=<dir> (lib-7.2.1 or lib-7.2.2, each with its own node_modules), so the
// project's own node_modules (7.2.1) is never upgraded. Connection settings come from scripts/lib/config.mjs,
// which does not import the driver.
//
// Run from MongoDB/ with C5 up and seeded:
//   node benchmark/scripts/extra/e22/scan-e22.mjs --lib=benchmark/scripts/extra/e22/lib-7.2.2 --out=benchmark/extension/e22/decrypt-scan-7.2.2.json
import { createHash, randomBytes } from "node:crypto";
import { readFileSync } from "node:fs";
import { mkdir, writeFile } from "node:fs/promises";
import { createRequire } from "node:module";
import os from "node:os";
import path from "node:path";
import { connectionSettings, rootDir } from "../../../../scripts/lib/config.mjs";

const arg = (name) => process.argv.find((value) => value.startsWith(`--${name}=`))?.slice(name.length + 3);
const libDir = path.resolve(arg("lib") ?? "");
const outFile = path.resolve(arg("out") ?? "");
if (!arg("lib") || !arg("out")) throw new Error("Usage: --lib=<library dir> --out=<output json>");

const require = createRequire(path.join(libDir, "package.json"));
const { Binary, ClientEncryption, MongoClient } = require("mongodb");
const { MongoCrypt } = require("mongodb-client-encryption");
const versions = {
  driver: require("mongodb/package.json").version,
  mongodbClientEncryption: require("mongodb-client-encryption/package.json").version,
  libmongocrypt: MongoCrypt.libmongocryptVersion
};

const LENGTH = 96;
const fillers = {
  deterministic: () => Buffer.from(Array.from({ length: LENGTH }, (_, i) => (i * 37 + 11) & 0xff)),
  random: () => randomBytes(LENGTH)
};
const sha256 = (buffer) => createHash("sha256").update(buffer).digest("hex");
const scrub = (text) => String(text ?? "").replace(/\s+/g, " ").slice(0, 160);

const settings = connectionSettings("C5", "hr_manager");
const client = new MongoClient(settings.uri, settings.options);
try {
  await client.connect();
  const encryption = new ClientEncryption(client, {
    keyVaultNamespace: "encryption.__keyVault",
    kmsProviders: { local: { key: readFileSync(path.join(rootDir, "keys", "generated", "local-master-key.bin")) } }
  });
  const scans = {};
  for (const [name, makeFiller] of Object.entries(fillers)) {
    const rows = [];
    for (let firstByte = 0; firstByte < 256; firstByte += 1) {
      const bytes = makeFiller();
      bytes[0] = firstByte;
      const input = Buffer.from(bytes);
      let outcome;
      let detail = "";
      let outputSha256 = null;
      try {
        const value = await encryption.decrypt(new Binary(bytes, 6));
        if (value instanceof Binary) {
          const output = Buffer.from(value.buffer.subarray(0, value.position));
          outputSha256 = sha256(output);
          outcome = value.sub_type === 6 && output.equals(input) ? "PASSTHROUGH_IDENTICAL" : "PASSTHROUGH_ALTERED";
        } else {
          outcome = "DECRYPTED";
          detail = typeof value;
        }
      } catch (error) {
        outcome = "ERROR";
        detail = scrub(error.message);
      }
      rows.push({ firstByte, outcome, inputSha256: sha256(input), outputSha256, detail });
    }
    scans[name] = {
      counts: rows.reduce((acc, r) => ({ ...acc, [r.outcome]: (acc[r.outcome] ?? 0) + 1 }), {}),
      errorFirstBytes: rows.filter((r) => r.outcome === "ERROR").map((r) => r.firstByte),
      errorMessages: [...new Set(rows.filter((r) => r.outcome === "ERROR").map((r) => r.detail))],
      rows
    };
    console.log(`${versions.libmongocrypt} ${name}: ${JSON.stringify(scans[name].counts)}`);
  }
  await mkdir(path.dirname(outFile), { recursive: true });
  await writeFile(outFile, `${JSON.stringify({
    experiment: "E22",
    generatedAt: new Date().toISOString(),
    versions,
    host: { cpuModel: os.cpus()[0]?.model?.trim() ?? null, logicalCpus: os.cpus().length, platform: `${os.platform()} ${os.release()}`, node: process.version },
    method: `ClientEncryption.decrypt (explicit) via hr_manager on C5; BinData subtype 6, ${LENGTH} bytes, first byte 0..255; bytes 1..${LENGTH - 1} from each filler pattern (same as E16)`,
    note: "Observed outcomes for this library version and these inputs only. PASSTHROUGH_IDENTICAL = returned Binary has subtype 6 and the input bytes.",
    scans
  }, null, 2)}\n`, "utf8");
} finally {
  await client.close();
}
