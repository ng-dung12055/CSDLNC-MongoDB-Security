import { readFileSync } from "node:fs";
import path from "node:path";
import { ClientEncryption } from "mongodb";
import { rootDir } from "./config.mjs";

export const keyVaultNamespace = "encryption.__keyVault";
export const keyAltName = "secure-hr-csfle-data-key";
export const csfleAlgorithm = "AEAD_AES_256_CBC_HMAC_SHA_512-Random";

export function loadLocalMasterKey() {
  const keyPath = path.join(rootDir, "keys", "generated", "local-master-key.bin");
  const key = readFileSync(keyPath);
  if (key.length !== 96) throw new Error(`Local KMS master key must be exactly 96 bytes; got ${key.length}.`);
  return key;
}

export function createClientEncryption(keyVaultClient) {
  return new ClientEncryption(keyVaultClient, {
    keyVaultNamespace,
    kmsProviders: { local: { key: loadLocalMasterKey() } }
  });
}

export async function ensureDataKey(keyVaultClient) {
  const keyVault = keyVaultClient.db("encryption").collection("__keyVault");
  await keyVault.createIndex(
    { keyAltNames: 1 },
    { unique: true, partialFilterExpression: { keyAltNames: { $exists: true } } }
  );
  const existing = await keyVault.findOne({ keyAltNames: keyAltName });
  const clientEncryption = createClientEncryption(keyVaultClient);
  const keyId = existing?._id ?? await clientEncryption.createDataKey("local", { keyAltNames: [keyAltName] });
  return { clientEncryption, keyId };
}

export async function getDataKeyId(keyVaultClient) {
  const key = await keyVaultClient.db("encryption").collection("__keyVault").findOne({ keyAltNames: keyAltName });
  if (!key) throw new Error("CSFLE data key is missing. Seed C4 with an administrative connection first.");
  return key._id;
}

export async function encryptValue(clientEncryption, keyId, value) {
  return clientEncryption.encrypt(value, { keyId, algorithm: csfleAlgorithm });
}

export async function encryptEmployeeFields(document, clientEncryption, keyId) {
  const [citizenId, salary, bankAccount] = await Promise.all([
    encryptValue(clientEncryption, keyId, document.citizenId),
    encryptValue(clientEncryption, keyId, document.salary),
    encryptValue(clientEncryption, keyId, document.bankAccount)
  ]);
  return { ...document, citizenId, salary, bankAccount };
}

export async function decryptEmployeeFields(document, clientEncryption) {
  if (!document) return document;
  const [citizenId, salary, bankAccount] = await Promise.all([
    clientEncryption.decrypt(document.citizenId),
    clientEncryption.decrypt(document.salary),
    clientEncryption.decrypt(document.bankAccount)
  ]);
  return { ...document, citizenId, salary, bankAccount };
}
