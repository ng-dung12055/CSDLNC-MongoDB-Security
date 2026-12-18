/**
 * Key-management experiment (extension E3) on a fresh C4 server.
 *
 *   K1  Customer Master Key rotation with rewrapManyDataKey: DEKs are re-wrapped from
 *       CMK v1 to CMK v2; collection ciphertext must stay byte-identical (envelope
 *       encryption) and only v2 may decrypt afterwards.
 *   K2  Crypto-shredding: one DEK per data subject; deleting a subject's DEK makes
 *       that subject's fields unrecoverable while others remain readable
 *       (right to erasure, Decree 13/2023/ND-CP / GDPR Art. 17).
 *   K3  DEK cache window: a ClientEncryption that already used the DEK may still
 *       decrypt shortly after deletion; a fresh process cannot.
 *
 * Lab-only local KMS keys are generated in memory and never written to disk.
 * Output: benchmark/extension/key-management/key-management.json
 */
import { randomBytes } from "node:crypto";
import { mkdir, writeFile } from "node:fs/promises";
import { fileURLToPath } from "node:url";
import path from "node:path";
import { ClientEncryption, MongoClient } from "mongodb";
import { connectionSettings, rootDir } from "../lib/config.mjs";
import { startConfig, stopConfig } from "../lab.mjs";

const outputDir = path.join(rootDir, "benchmark", "extension", "key-management");
const RANDOM = "AEAD_AES_256_CBC_HMAC_SHA_512-Random";
const ROTATION_DOCS = 1000;
const ROTATION_KEYS = 10;
const SUBJECTS = 100;

async function attempt(callback) {
  try {
    return { ok: true, value: await callback() };
  } catch (error) {
    return { ok: false, error: String(error.message).slice(0, 200) };
  }
}

export async function runKeyManagementExperiment() {
  startConfig("C4", { fresh: true });
  const settings = connectionSettings("C4", "root");
  const client = new MongoClient(settings.uri, settings.options);
  const results = { generatedAt: new Date().toISOString(), server: "C4 (SCRAM + requireTLS)", kms: "local (lab only, in-memory keys)" };
  try {
    await client.connect();
    const lab = client.db("crypto_lab");
    await lab.dropDatabase();

    // ---------------- K1: CMK rotation ----------------
    const namespace = "encryption.__keyVault_rotation";
    await client.db("encryption").collection("__keyVault_rotation").drop().catch(() => {});
    const cmkV1 = randomBytes(96);
    const cmkV2 = randomBytes(96);
    const ceV1 = new ClientEncryption(client, { keyVaultNamespace: namespace, kmsProviders: { "local:v1": { key: cmkV1 } } });
    const dekIds = [];
    for (let i = 0; i < ROTATION_KEYS; i += 1) dekIds.push(await ceV1.createDataKey("local:v1", { keyAltNames: [`rotation-dek-${i}`] }));
    const rotation = lab.collection("rotation");
    const docs = [];
    for (let i = 0; i < ROTATION_DOCS; i += 1) docs.push({ _id: i, secret: await ceV1.encrypt(`SYN-SECRET-${String(i).padStart(6, "0")}`, { keyId: dekIds[i % ROTATION_KEYS], algorithm: RANDOM }) });
    await rotation.insertMany(docs);
    const before = await rotation.find({}).sort({ _id: 1 }).toArray();
    const wrappedBefore = await client.db("encryption").collection("__keyVault_rotation").find({}).toArray();

    const ceBoth = new ClientEncryption(client, { keyVaultNamespace: namespace, kmsProviders: { "local:v1": { key: cmkV1 }, "local:v2": { key: cmkV2 } } });
    const rewrapStarted = performance.now();
    const rewrap = await ceBoth.rewrapManyDataKey({}, { provider: "local:v2" });
    const rewrapMs = performance.now() - rewrapStarted;

    const after = await rotation.find({}).sort({ _id: 1 }).toArray();
    const ciphertextUnchanged = before.every((doc, index) => Buffer.compare(Buffer.from(doc.secret.buffer), Buffer.from(after[index].secret.buffer)) === 0);
    const wrappedAfter = await client.db("encryption").collection("__keyVault_rotation").find({}).toArray();
    const keyMaterialChanged = wrappedAfter.every((key) => !wrappedBefore.some((old) => Buffer.compare(Buffer.from(old.keyMaterial.buffer), Buffer.from(key.keyMaterial.buffer)) === 0));
    const providersAfter = [...new Set(wrappedAfter.map((key) => key.masterKey.provider))];

    const decryptAll = async (kmsProviders) => {
      const verifierClient = new MongoClient(settings.uri, settings.options); // fresh process-like client: empty DEK cache
      await verifierClient.connect();
      try {
        const ce = new ClientEncryption(verifierClient, { keyVaultNamespace: namespace, kmsProviders });
        let ok = 0;
        let firstError = null;
        for (const doc of after) {
          const r = await attempt(() => ce.decrypt(doc.secret));
          if (r.ok && r.value === `SYN-SECRET-${String(doc._id).padStart(6, "0")}`) ok += 1; else firstError ??= r.error;
        }
        return { decrypted: ok, total: after.length, firstError };
      } finally {
        await verifierClient.close();
      }
    };
    results.K1 = {
      title: "Xoay vòng CMK bằng rewrapManyDataKey",
      deks: ROTATION_KEYS,
      encryptedDocuments: ROTATION_DOCS,
      rewrappedKeys: rewrap.bulkWriteResult?.modifiedCount ?? null,
      rewrapDurationMs: Number(rewrapMs.toFixed(2)),
      collectionCiphertextByteIdentical: ciphertextUnchanged,
      wrappedKeyMaterialChanged: keyMaterialChanged,
      masterKeyProviderAfter: providersAfter,
      decryptWithNewCmkOnly: await decryptAll({ "local:v2": { key: cmkV2 } }),
      decryptWithOldCmkOnly: await decryptAll({ "local:v1": { key: cmkV1 } })
    };
    results.K1.pass = results.K1.collectionCiphertextByteIdentical && results.K1.wrappedKeyMaterialChanged
      && results.K1.decryptWithNewCmkOnly.decrypted === ROTATION_DOCS && results.K1.decryptWithOldCmkOnly.decrypted === 0;
    console.log("K1", JSON.stringify(results.K1));

    // ---------------- K2 + K3: crypto-shredding ----------------
    const shredNamespace = "encryption.__keyVault_subjects";
    await client.db("encryption").collection("__keyVault_subjects").drop().catch(() => {});
    const cmk = randomBytes(96);
    const kms = { local: { key: cmk } };
    const ce = new ClientEncryption(client, { keyVaultNamespace: shredNamespace, kmsProviders: kms });
    const subjects = lab.collection("subjects");
    const subjectDeks = [];
    for (let i = 1; i <= SUBJECTS; i += 1) {
      const code = `EMP${String(i).padStart(6, "0")}`;
      const keyId = await ce.createDataKey("local", { keyAltNames: [`subject-${code}`] });
      subjectDeks.push(keyId);
      await subjects.insertOne({ _id: code, citizenId: await ce.encrypt(`SYN-CID-${String(i).padStart(8, "0")}`, { keyId, algorithm: RANDOM }) });
    }
    const victim = "EMP000007";
    const victimDoc = await subjects.findOne({ _id: victim });
    const warmDecrypt = await attempt(() => ce.decrypt(victimDoc.citizenId)); // loads DEK into this instance's cache
    const deleteStarted = performance.now();
    const deleted = await ce.deleteKey(subjectDeks[6]);
    const deleteMs = performance.now() - deleteStarted;
    const cachedAfterDelete = await attempt(() => ce.decrypt(victimDoc.citizenId));

    const freshClient = new MongoClient(settings.uri, settings.options);
    await freshClient.connect();
    let freshResults;
    try {
      const freshCe = new ClientEncryption(freshClient, { keyVaultNamespace: shredNamespace, kmsProviders: kms });
      let readable = 0;
      let unreadable = 0;
      let victimError = null;
      for (const doc of await subjects.find({}).sort({ _id: 1 }).toArray()) {
        const r = await attempt(() => freshCe.decrypt(doc.citizenId));
        if (r.ok) readable += 1; else { unreadable += 1; if (doc._id === victim) victimError = r.error; }
      }
      freshResults = { readable, unreadable, victimError };
    } finally {
      await freshClient.close();
    }
    results.K2 = {
      title: "Crypto-shredding: mỗi chủ thể dữ liệu một DEK",
      subjects: SUBJECTS,
      victim,
      deleteKeyDeletedCount: deleted.deletedCount,
      deleteKeyDurationMs: Number(deleteMs.toFixed(2)),
      victimCiphertextStillStored: Boolean(await subjects.findOne({ _id: victim })),
      afterShreddingFreshClient: freshResults,
      pass: freshResults.readable === SUBJECTS - 1 && freshResults.unreadable === 1 && freshResults.victimError !== null
    };
    results.K3 = {
      title: "Cửa sổ cache DEK sau khi xóa khóa",
      decryptBeforeDelete: warmDecrypt.ok,
      sameInstanceDecryptRightAfterDelete: cachedAfterDelete.ok,
      freshInstanceDecryptAfterDelete: freshResults.victimError === null,
      interpretation: cachedAfterDelete.ok
        ? "Instance đã dùng DEK vẫn giải mã được ngay sau deleteKey (DEK còn trong cache của libmongocrypt); hiệu lực shredding chỉ tuyệt đối với process mới hoặc sau khi cache hết hạn."
        : "Instance cũ cũng không giải mã được sau deleteKey."
    };
    console.log("K2", JSON.stringify(results.K2));
    console.log("K3", JSON.stringify(results.K3));

    await mkdir(outputDir, { recursive: true });
    await writeFile(path.join(outputDir, "key-management.json"), `${JSON.stringify(results, null, 2)}\n`, "utf8");
    await lab.dropDatabase();
    return results;
  } finally {
    await client.close();
    stopConfig("C4", { volumes: true });
  }
}

if (path.resolve(process.argv[1] ?? "") === fileURLToPath(import.meta.url)) {
  runKeyManagementExperiment().catch((error) => {
    console.error(error);
    process.exitCode = 1;
  });
}
