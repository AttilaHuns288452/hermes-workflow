# hermes-workflow

Public skill library, routing brain (`/decide`), Startup OS templates/tools, and documentation site for **Hermes Agent**.

## Non-Negotiable Rules
1. **Public repo safety:** never commit API keys, tokens, `.env` files, runtime SQLite DBs, personal/client names, or machine-specific `/home/<user>` paths outside `skills/`.
2. **Preserve test invariants:** `tests/test_public_validation.py` checks `config.yaml.template`, README/catalog skill counts, secret patterns, and drift-checker behavior.
3. **Never hand-edit `docs/`:** `docs/` is generated from `src/` by `npm run build` for GitHub Pages (`master:/docs`).
4. **Verify against `origin/master`:** confirm commits and files on the default branch, not just local feature branches.

## Key Commands
```bash
# Full local pre-push gate (validate_repo, audit_skills, audit_public_secrets, pytest, repo_drift, py_compile)
./scripts/pre-push.sh

# Frontend & skills lint
npm run lint
npm run lint:skills

# Build GitHub Pages site (only when src/ changes)
npm run build

# Sync shared skills from a local ~/.hermes/skills tree
python3 scripts/sync_repo_skills.py --dry-run
python3 scripts/sync_repo_skills.py
```

## Layout
- `skills/`: portable `SKILL.md` library (`573` active repository skills across `44` categories)
- `startup-os/`: portable CRM, Ops/KPI/Telemetry CLI, Video Ad engine, SQL schemas, Workflows A to D, and project templates
- `NEXUS.md`: optional Gen-3 local-first control plane & cross-harness IDE interop architecture
- `team/`: multi-agent organizational charter (`CHARTER.md`) and role `SOUL.md` contracts
- `scripts/`: validators, drift checker, skill sync, backup/restore, ops measurement, and `qa_screenshot.py`
- `src/` -> `docs/`: Vite + React showcase site served via GitHub Pages
- `tests/`: pytest validation suite
