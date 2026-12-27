# Local backend fixture for auth-gated QA

Use when the Android app needs a signed-in session and the only safe path is a disposable API and seed account. Run this before building the APK so the emulator API URL is known (`http://10.0.2.2:<port>`).

1. Read the server env/schema to identify required service connections, but never print provider keys or copy hosted database/Redis URLs. Create loopback-only disposable Postgres and Redis containers on non-default ports; use plain `docker run` if the compose path is blocked, and remove them by name at cleanup.
2. Apply the repository's committed migration, not an invented schema. Install extensions the schema needs (for example `citext`). If the schema uses `uuidv7()` and the local PostgreSQL version lacks it, add a fixture-only SQL shim in the disposable database and record the deviation in the report. If the Prisma CLI is unavailable, apply the committed SQL through the repository's installed database client (`pg`) after reading the actual client imports.
3. Seed one QA account through the repo's local-only seed script, with `DATABASE_URL` and any required secrets supplied via environment. Never bypass a script that refuses production or non-local databases. Do not put the seed password in argv, shell history, the report, or evidence; use a scratch env file and delete it during cleanup.
4. Start the API in its own transient `systemd-run --user --scope` unit with only the scratch env exported. Capture stdout/stderr to a run log you can place in the evidence bundle.
5. Prove the fixture at the app boundary: API process listening; protected endpoint returns 401 without auth; seeded sign-in returns 200 with expected tokens; a session row exists; record `user_sessions` count before and after the app sign-in to prove a real write.
6. Teardown: stop the API unit, remove the database/Redis containers, confirm the ports no longer listen, delete the scratch env file, and record all of it in `cleanup.txt`.

Do not point the build at a hosted database or verify sign-in against a real account during QA.