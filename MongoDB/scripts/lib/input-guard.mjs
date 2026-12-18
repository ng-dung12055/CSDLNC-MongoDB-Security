/**
 * Application-layer defence against NoSQL operator injection (OWASP: NoSQL Injection).
 *
 * A typical vulnerable Node.js handler copies JSON request fields straight into a
 * filter: findOne({ employeeCode: body.code }). If the attacker sends
 * {"code": {"$ne": null}} the filter becomes a predicate that matches any document.
 * MongoDB itself cannot tell this apart from a legitimate query, so the control must
 * live in the application: accept only scalar values and refuse operator keys.
 */
export class InputValidationError extends Error {
  constructor(message) {
    super(message);
    this.name = "InputValidationError";
  }
}

/** Accepts only a non-empty string scalar (no objects, arrays, numbers coerced from objects). */
export function requireString(value, field, { maxLength = 128, pattern } = {}) {
  if (typeof value !== "string") {
    throw new InputValidationError(`${field} must be a string scalar; received ${value === null ? "null" : Array.isArray(value) ? "array" : typeof value}.`);
  }
  if (value.length === 0 || value.length > maxLength) throw new InputValidationError(`${field} length is out of range.`);
  if (pattern && !pattern.test(value)) throw new InputValidationError(`${field} does not match the allowed pattern.`);
  return value;
}

/** Recursively rejects keys that start with "$" or contain "." (operator/path injection). */
export function assertNoOperatorKeys(value, path = "input") {
  if (value === null || typeof value !== "object") return value;
  if (Array.isArray(value)) {
    value.forEach((item, index) => assertNoOperatorKeys(item, `${path}[${index}]`));
    return value;
  }
  for (const [key, nested] of Object.entries(value)) {
    if (key.startsWith("$") || key.includes(".")) throw new InputValidationError(`Operator or dotted key '${key}' is not allowed at ${path}.`);
    assertNoOperatorKeys(nested, `${path}.${key}`);
  }
  return value;
}

/** Vulnerable lookup used only to demonstrate attack A8. Never use in real code. */
export function vulnerableEmployeeLookup(collection, body) {
  return collection.findOne({ employeeCode: body.code, email: body.email }, { projection: { employeeCode: 1 } });
}

/** Hardened equivalent: strict type/pattern checks before the value reaches the driver. */
export function safeEmployeeLookup(collection, body) {
  assertNoOperatorKeys(body, "body");
  const code = requireString(body.code, "code", { maxLength: 80, pattern: /^[A-Z0-9-]{3,80}$/ });
  const email = requireString(body.email, "email", { maxLength: 254, pattern: /^[^@\s]+@[^@\s]+$/ });
  return collection.findOne({ employeeCode: code, email }, { projection: { employeeCode: 1 } });
}
