---
name: demo-account-recovery
description: Use when asked for an app's demo or test login.
version: 1.0.0
author: Hermes Agent
license: MIT
metadata:
  hermes:
    tags:
    - credentials
    - testing
    - qa
    - postgres
    related_skills:
    - session-history-mining
    - webapp-release-qa
---

# Demo / Test Account Recovery

## When to Use

Use when the user asks "what's the demo account for <app>", "give me a test login", "what password do I use", or a QA/audit run needs an authenticated session on an app whose accounts are seeded in a database.

The deliverable is an evidence-backed credential, not a recollection.

## Rules

- **The repo is the first place to look, never the last word.** Seeded accounts are usually created by a script that reads `SEED_EMAIL` / `SEED_PASSWORD` from the environment. Finding the script without the values means the account exists but its secret lives elsewhere; it does not mean no account exists.
- **A credential created in an earlier session is recoverable.** Search session history before telling the user it does not exist. The creation turn usually carries the email, display name, and seed command.
- **Verify before reporting.** An unchecked password is a guess even if you remember creating it. A session transcript is a claim; the stored hash or a real sign-in response is evidence.
- **Print the credential, not the surroundings.** Report only the demo/test account requested. Never print `DATABASE_URL`, password hashes, tokens, or other users' emails.
- **State what the account needs to work** (API running, alias inbox, demo-data action).

## Procedure

1. **Map the auth in the repo.** Scope the grep to the project and exclude generated trees:
   ```bash
   grep -rn "SEED_EMAIL\|SEED_PASSWORD\|demo account\|demo@\|password_hash" \
     <repo> --include='*.mjs' --include='*.ts' --include='*.js' --include='*.md' \
     | grep -v node_modules | grep -v /dist/
   ```
   Read the seed script for the email default, any password default (older revisions often carry one), the table names, and whether env values are now mandatory.
2. **Recover what was created earlier.** `session_search(query="<app> demo account credentials")`, then search inside the matching session for `SEED_PASSWORD` or the email. A `***` in the transcript is Hermes' tool-output redaction, not the value: take the secret from the seed command's environment or from an earlier revision of the script that still had a literal default.
3. **Verify against the live database.** Run from the server directory so `pg`, `argon2`, and `dotenv` resolve:
   ```bash
   EMAILS=a@x,b@y PASSWORD='...' node <skill-dir>/scripts/verify-password-hash.mjs
   ```
   Output is `email | name | status | has_password | match` and nothing else. Adapt the table names in the script if the schema differs.
4. **Prefer an end-to-end probe when the API is up**: `POST /api/auth/signin` then `GET /api/auth/me` with the token, and report that as the evidence. If the API is down, the hash check proves the stored credential; say plainly that the app needs the server running to accept it.
5. **Answer in one block:** account type, email, password, and the operational caveat (API must run, "or load demo data" for content, alias resets land in one inbox). If the current seed script no longer carries the default, say the account is not reproducible through the seed and offer to create a fresh one.

## Pitfalls

- **Do not reset an existing account's password to "recover" it.** It may be shared with teammates or used by a live demo; create a new account with the user's go-ahead instead.
- **Do not grep the whole home directory for `SEED_EMAIL`.** It walks `node_modules` in every project and times out; scope to the project and exclude generated trees.
- **A `demo@example.com` string in app code can be a prototype leftover** (a storage-key special case, a placeholder), not a real row. Confirm the account exists in the live store.
- **Seed scripts change.** Later hardening (env-only credentials, local-only database guards) makes an old seeded account impossible to recreate. Verify the account, not the script.

## Files

- `scripts/verify-password-hash.mjs` — argon2 hash check against Postgres; prints booleans only.
