# hermes-colab plugin

Runs Python scripts / notebooks on Google Colab GPUs from a Hermes chat. Installed at `~/.hermes/plugins/hermes-colab` (tools: `colab_run`, `colab_status`, `colab_logs`, `colab_resume`, `colab_cancel`, `colab_runtimes`, `colab_release_runtime`, `colab_doctor`; Desktop Colab page reads the same run store).

## Setup requirements

- `colab_doctor` is the readiness gate. `missing: HERMES_COLAB_CLIENT_ID, HERMES_COLAB_CLIENT_SECRET` means the Google OAuth client step is not done — the plugin itself is fine.
- Needs a Google Cloud OAuth client of type **Desktop app** (user's own project; consent screen External with the Colab Google account added as a Test user). Web-type clients cannot serve the desktop flow: check the downloaded JSON's top-level key — `"installed"` is Desktop, `"web"` is Web (and usually has no redirect URIs). Never repurpose another project's Web client credentials.
- Configure: `hermes config set HERMES_COLAB_CLIENT_ID <id>` and `hermes config set HERMES_COLAB_CLIENT_SECRET <secret>` (or paste both in Settings → Plugins → hermes-colab), then sign in once: `hermes auth add hermes-colab:google`.
- **The sign-in command only runs in the user's own terminal.** `hermes auth add <plugin>:<oauth-id>` refuses inside an agent / gateway / cron session (the unattended guard in `hermes_cli/plugin_oauth.py`): exit 1 with "signs you in through a browser; run it in your own terminal, not from a gateway, cron job or agent session." Do not retry or wrap it — set the config vars, hand the user that exact one-line command, wait for their confirmation, then re-run `colab_doctor`. Until then the doctor stays red with "Not signed in to google for plugin 'hermes-colab'" while the OAuth client vars check is already green.
- Creating that OAuth client is a human step in the Google Cloud console. Until it exists, report the blocker plus the 3-step setup path; the plugin's own test suite still validates the code.

## Testing without credentials

- Throwaway venv outside the plugin dir; dev deps from its pyproject: `httpx`, `websockets`, `pytest`, `ruff`, `jupyter_server`, `ipykernel`, `fastapi`. Then `cd ~/.hermes/plugins/hermes-colab && <venv>/bin/python -m pytest tests -q` → all pass (last run 66 passed, ~31s; the suite spins up a local Jupyter server as the VM stand-in).
- End-to-end proof after sign-in: `colab_doctor` all green, then `colab_run` a small script (`nvidia-smi` + a torch matmul) on the default T4 and confirm `colab_status`/`colab_logs`/synced outputs come home.
- **Where the job code lives matters.** The plugin refuses the home directory itself, `HERMES_HOME` (`~/.hermes`, so the shared scratch dir is out), `~/.ssh` and `~/.config` as code or output locations. Put the smoke script in a normal project dir such as `~/Documents/Projects/<job>/smoke.py`; outputs default to `<code folder>/colab_runs/<run id>/outputs/` and `result.json` lands there.
- `colab_run` returns at once (state `queued` → `running` → `succeeded`, ~30-60 s for a torch smoke). Poll `colab_status` and `colab_logs`; a good smoke prints GPU name/VRAM/driver, torch version, CUDA availability and a 4096x4096 matmul time, writing `result.json` to `$HERMES_COLAB_OUTPUT_DIR`. With `keep_runtime` off the T4 runtime is released on finish and `colab_runtimes` comes back empty — check that too, no leaked compute units.
