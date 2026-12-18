/* global db */

const required = ["MONGO_APP_USERNAME", "MONGO_APP_PASSWORD"];
for (const name of required) {
  if (!process.env[name] || process.env[name].startsWith("CHANGE_ME")) {
    throw new Error(`Missing generated lab secret: ${name}`);
  }
}

const secureDb = db.getSiblingDB("secure_hr_db");
secureDb.createUser({
  user: process.env.MONGO_APP_USERNAME,
  pwd: process.env.MONGO_APP_PASSWORD,
  mechanisms: ["SCRAM-SHA-256"],
  roles: [{ role: "readWrite", db: "secure_hr_db" }]
});

print("C1 application user created with the broad built-in readWrite role.");

