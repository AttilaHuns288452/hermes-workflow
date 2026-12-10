# Plugin dashboard API debugging

## Symptom

A plugin pane (Security, etc.) shows "API error", "Security service request failed", or a generic 500. The gateway log has the real cause:

    ERROR <plugin>.dashboard: GET /api/plugins/<plugin>/scans/<id>/coverage: response of 3058976 bytes exceeds the 2097152 byte cap

`MAX_JSON_BYTES = 2 * 1024 * 1024` is enforced by the plugin's route class. It returns a generic `internal_error`; the cause is only logged (with secrets redacted).

## Diagnose before editing

1. Tail `~/.hermes/logs/gateway.log` and the desktop log, and match the failing path and byte count.
2. Reproduce at the service layer: import the plugin package, instantiate its service against the real data dir, and measure `len(json.dumps(payload, separators=(',', ':')))` plus the size of each top-level key. Do not trust the UI message alone.
3. Separate a 500 from a 409. A 409 `conflict` is a state refusal, not a crash. For scan plugins, `resume` legitimately fails when the target snapshot changed (`snapshot changed; start a new scan`); do not "fix" that by allowing stale resumes.
4. Read the source of truth for the record: for scan plugins, its SQLite store and the scan's `status`, `sealed_at`, and target snapshot digest.

## Bound the producer, not the cap

Raising `MAX_JSON_BYTES` only moves the failure to the next larger repo. Return a summary view:

- Cap long row lists (units, gaps, findings) to a few hundred.
- Add `unitsTotal` / `gapsTotal` and counts by state or kind so the UI does not under-report.
- Group repetitive rows by reason instead of listing every path.
- Enforce a byte budget and halve the capped lists until the payload fits, because notes and evidence can still be large.
- Keep the full document in the sealed/exported artifact. The dashboard is a view, not the archive.

Pseudo-code:

    VIEW_UNIT_LIMIT = 500
    VIEW_GAP_LIMIT = 200
    VIEW_BUDGET_BYTES = 1_500_000

    units = result.get('units')
    if isinstance(units, list) and len(units) > VIEW_UNIT_LIMIT:
        result['unitsTotal'] = len(units)
        result['unitCounts'] = count_by(units, ('kind', 'state'))
        result['units'] = units[:VIEW_UNIT_LIMIT]

    while len(json.dumps(result, separators=(',', ':')).encode()) > VIEW_BUDGET_BYTES:
        shrink_one_list()

Update the UI to read the total (`coverage.gapsTotal ?? gaps.length`) and say "(first N shown)" when the list is capped.

## Actionable conflict messages

The route class maps every `SecurityError` to a generic message. To show a safe, specific reason, use an exact whitelist of known conflict strings. Never pass arbitrary exception text through: it can contain target paths, lease holders, or secrets.

    _SAFE_CONFLICT_MESSAGES = {
        'snapshot changed; start a new scan',
        'scan is canceled; resume before submitting work',
    }
    detail = str(exc)
    _error(exc.code, detail if exc.code == 'conflict' and detail in _SAFE_CONFLICT_MESSAGES else None)

## Where the code actually runs

- Plugin source: `~/.hermes/plugins/<name>/` (`dashboard/plugin_api.py`, `desktop/plugin.js`, `hermes_<name>/service.py`).
- Desktop UI copy: `~/.hermes/desktop-plugins/<name>/plugin.js`. Edit the source, then copy to this path or use Capabilities -> Plugins -> Rescan; otherwise the pane can keep the old UI.
- The control-socket `reload-plugins` verb (`gateway.control_socket.reload_gateway_plugins(home)`) re-discovers plugin handlers and rewires adapters, but dashboard API routers are mounted when the web server imports. A changed `plugin_api.py` or service module needs a gateway/app restart; a changed `plugin.js` needs a Desktop rescan or reload.
- `hermes plugins doctor <plugin-path> --ci` validates a plugin. With no target it treats the current directory as the plugin and errors when cwd is not a plugin.
- `hermes plugins check-updates` lists available versions. A catalog update replaces the plugin directory and overwrites local patches; re-apply them after updating or keep them in an idempotent ensure script.

## Verify

- Service probe: `len(json.dumps(view, separators=(',', ':')).encode()) < 2 * 1024 * 1024` for the largest real record, and below the plugin's own budget.
- API probe: import `dashboard/plugin_api.py` into a FastAPI TestClient with the real `HERMES_HOME`; assert the failing route returns 200 and the conflict route returns 409 with the actionable message.
- Run the plugin's own tests from the plugin root with a generation venv python (`~/.hermes/installs/*/environments/*/venv/bin/python -m pytest` or `~/.hermes/hermes-agent/venv/bin/pytest`).
- `node --check desktop/plugin.js` after UI edits.

## Pitfalls

- The 2 MiB check applies only to `application/json` responses; streaming or HTML responses bypass it and hide the same scaling problem.
- A capped list without a total makes the UI under-report. Always pair the cap with `*Total` and grouped counts.
- The plugin's generic error map intentionally hides internal details. Add a whitelist for exact safe messages rather than echoing exception text.
- Editing only `~/.hermes/plugins/.../desktop/plugin.js` does not update the running Desktop, which reads the `~/.hermes/desktop-plugins/` copy.
