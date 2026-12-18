// Scan of ClientEncryption.decrypt on forged BinData subtype 6 values, one per first byte 0..255.
// Purpose: record raw evidence of the libmongocrypt pass-through behaviour (CVE-2026-106434,
// fixed in libmongocrypt 1.20.5) on the lab's library version. Client-side only: it reads the
// key vault through hr_manager (find) and writes nothing to MongoDB.
// Two filler patterns are used for bytes 1..95: a fixed deterministic pattern and random bytes,
// so the result does not depend on one particular filler.
import { randomBytes } from "node:crypto";
import { mkdir, writeFile } from "node:fs/promises";
import path from "node:path";
import { Binary, MongoClient } from "mongodb";
import { connectionSettings, rootDir } from "../lib/config.mjs";
import { createClientEncryption } from "../lib/encryption.mjs";
import { hostInfo, scrub } from "./lib/probe-common.mjs";

const LENGTH = 96;
const fillers = {
  deterministic: () => Buffer.from(Array.from({ length: LENGTH }, (_, i) => (i * 37 + 11) & 0xff)),
  random: () => randomBytes(LENGTH)
};

const settings = connectionSettings("C5", "hr_manager");
const client = new MongoClient(settings.uri, settings.options);

try {
  await client.connect();
  const encryption = createClientEncryption(client);
  const scans = {};
  for (const [name, makeFiller] of Object.entries(fillers)) {
    const rows = [];
    for (let firstByte = 0; firstByte < 256; firstByte += 1) {
      const bytes = makeFiller();
      bytes[0] = firstByte;
      let outcome;
      let detail = "";
      try {
        const value = await encryption.decrypt(new Binary(bytes, 6));
        outcome = value instanceof Binary ? "PASSTHROUGH" : "DECRYPTED";
        if (outcome === "DECRYPTED") detail = typeof value;
      } catch (error) {
        outcome = "ERROR";
        detail = scrub(error.message).slice(0, 160);
      }
      rows.push({ firstByte, outcome, detail });
    }
    const errorBytes = rows.filter((r) => r.outcome === "ERROR").map((r) => r.firstByte);
    scans[name] = {
      counts: rows.reduce((acc, r) => ({ ...acc, [r.outcome]: (acc[r.outcome] ?? 0) + 1 }), {}),
      errorFirstBytes: errorBytes,
      rows
    };
    console.log(`${name}: ${JSON.stringify(scans[name].counts)}; error first bytes: ${errorBytes.join(", ")}`);
  }

  const outputDir = path.join(rootDir, "benchmark", "extension", "security-write-probes");
  await mkdir(outputDir, { recursive: true });
  await writeFile(path.join(outputDir, "decrypt-passthrough-scan.json"), `${JSON.stringify({
    generatedAt: new Date().toISOString(),
    host: hostInfo(),
    method: `ClientEncryption.decrypt (driver, explicit) via hr_manager on C5; BinData subtype 6, ${LENGTH} bytes, first byte 0..255; bytes 1..${LENGTH - 1} from each filler pattern`,
    reference: "CVE-2026-106434 / MONGOCRYPT-966: explicit decryption returns an unrecognized payload unchanged in libmongocrypt 1.5.0 to before 1.20.5",
    note: "Observed counts for this library version and these inputs only; not a probability for every blob or version.",
    scans
  }, null, 2)}\n`, "utf8");
} finally {
  await client.close();
}
