// Error classification for the security test suites (SEC01-SEC22, attack matrix A1-A9).
//
// Added 19/12/2026 (E21). Before this change, run-security-tests.mjs scored any thrown error as PASS in
// its "expect denied" tests, and run-attack-matrix.mjs recorded any failure as BLOCKED. A denial counts
// only when the server (or the application guard) refused the operation for the expected reason. A
// connection refusal, a server-selection timeout or any other error is ERROR (inconclusive), never PASS.

const ENVIRONMENT_ERROR_NAMES = new Set([
  "MongoServerSelectionError",
  "MongoNetworkError",
  "MongoNetworkTimeoutError",
  "MongoTopologyClosedError",
  "MongoTimeoutError",
  "MongoNotConnectedError"
]);

// Expected refusals, by the layer that is supposed to refuse.
export const EXPECTED = Object.freeze({
  // Command sent without credentials to a server with authorization enabled.
  unauthenticated: { codes: [13], message: /requires authentication/i, layer: "Authentication (code 13 Unauthorized)" },
  // SCRAM conversation rejected.
  badCredentials: { codes: [18], layer: "Authentication (code 18 AuthenticationFailed)" },
  // Authenticated user lacks the privilege.
  unauthorized: { codes: [13], message: /not authorized/i, layer: "RBAC (code 13 Unauthorized)" },
  // $jsonSchema validator refused the document.
  validation: { codes: [121], layer: "$jsonSchema (code 121 DocumentValidationFailure)" },
  // Server-side JavaScript disabled (security.javascriptEnabled: false). The code is recorded, the message decides.
  javascriptDisabled: { message: /globalScriptEngine|javascript.*(disabled|not enabled)/i, layer: "security.javascriptEnabled=false" },
  // Application-layer input guard (scripts/lib/input-guard.mjs).
  inputGuard: { names: ["InputValidationError"], layer: "Input guard (InputValidationError)" }
});

export function errorInfo(error) {
  // A wrapped error (for example a key vault refusal surfaced through ClientEncryption) keeps the server code in `cause`.
  const cause = error?.cause && typeof error.cause === "object" ? error.cause : null;
  const code = error?.code ?? error?.writeErrors?.[0]?.code ?? error?.errorResponse?.code ?? cause?.code ?? null;
  const codeName = error?.codeName ?? error?.errorResponse?.codeName ?? cause?.codeName ?? null;
  const name = error?.name ?? null;
  const message = String(error?.errmsg ?? error?.message ?? error).replace(/\s+/g, " ");
  const environment = ENVIRONMENT_ERROR_NAMES.has(name) || ENVIRONMENT_ERROR_NAMES.has(cause?.name)
    || /ECONNREFUSED|ETIMEDOUT|ENOTFOUND|EAI_AGAIN|ECONNRESET|socket hang up|timed out/i.test(message);
  return { name, code: typeof code === "number" ? code : null, codeName, message, environment };
}

export function matches(info, expected) {
  if (!info || info.environment) return false;
  if (expected.codes && !expected.codes.includes(info.code)) return false;
  if (expected.names && !expected.names.includes(info.name)) return false;
  if (expected.message && !expected.message.test(info.message)) return false;
  return true;
}

// PASS when the refusal matches the expectation; ERROR otherwise (environment or unexpected error).
export function classifyDenial(info, expected) {
  if (matches(info, expected)) return { status: "PASS", reason: `Rejected by ${expected.layer}` };
  if (info?.environment) return { status: "ERROR", reason: `Environment error (${info.name}): not evidence of a security control` };
  return { status: "ERROR", reason: `Unexpected error (${info?.name ?? "?"}, code ${info?.code ?? "none"}): not the expected refusal (${expected.layer})` };
}

// A plaintext connection to a requireTLS server: the TCP connection is accepted and then closed by the server.
// "Closed" is expected; "refused" or "timed out" means the server was not reachable, which proves nothing.
export function isServerClosedConnection(info) {
  if (!info) return false;
  if (/ECONNREFUSED|ETIMEDOUT|ENOTFOUND|EAI_AGAIN|timed out/i.test(info.message)) return false;
  return /closed|ECONNRESET|socket hang up/i.test(info.message);
}
