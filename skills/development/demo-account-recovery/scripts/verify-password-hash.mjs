// Verify a candidate password against the stored argon2 hash without the API.
//
//   EMAILS=demo@x,test@x PASSWORD='...' node verify-password-hash.mjs
//
// Run from the app's server directory so pg/argon2/dotenv resolve from its
// node_modules. Adapt the table/column names below when the schema differs.
// Prints email | display name | status | has_password | match, never a hash.
import "dotenv/config";
import pg from "pg";
import argon2 from "argon2";

const emails = (process.env.EMAILS ?? "")
  .split(",")
  .map(s => s.trim().toLowerCase())
  .filter(Boolean);
const password = process.env.PASSWORD ?? "";

if (!emails.length || !password) {
  console.error("Set EMAILS=a@x,b@y and PASSWORD=...");
  process.exit(2);
}
if (!process.env.DATABASE_URL) {
  console.error("DATABASE_URL is missing; run from the server directory with its .env");
  process.exit(2);
}

const client = new pg.Client({ connectionString: process.env.DATABASE_URL });
await client.connect();

try {
  for (const email of emails) {
    const result = await client.query(
      `select u.email, u.display_name, u.status, uc.password_hash
         from users u
         left join user_credentials uc on uc.user_id = u.id
        where u.email = $1`,
      [email],
    );
    if (!result.rows.length) {
      console.log(`${email} | NOT FOUND`);
      continue;
    }
    const row = result.rows[0];
    const match = row.password_hash
      ? await argon2.verify(row.password_hash, password)
      : false;
    console.log(
      [row.email, row.display_name, row.status, Boolean(row.password_hash), match].join(" | "),
    );
  }
} finally {
  await client.end();
}
