---
name: proton-game-crash-triage
description: Use when a Proton game crashes, black-screens or lags.
version: 1.0.0
author: Hermes Agent
license: MIT
metadata:
  hermes:
    tags: [steam, proton, linux, crash, deadlock, vram, nvidia]
    related_skills: [steam-proton-launch-fixes, wine-app-crash-fixes, wine-game-modding]
---

# Proton Game Crash Triage

## When to Use
- A Steam/Proton game now boots, reaches a menu or a cutscene, then dies, freezes or vanishes when the user clicks through ("it stopped again").
- The launch-time prefix failure is already fixed (`steam-proton-launch-fixes`); the remaining fault happens inside the game process.
- A game's own log names a watchdog deadlock, device loss, or VRAM shortage.
- The game boots but renders a black screen while the process stays alive, or the user says it is "laggy" / dropping frames after launch.
- Loading screens run 60+ s, combat hitches, or the install sits on an external / spinning disk (`references/storage-and-disk-bottlenecks.md`).

Not for: the game never starting, prefix setup `OSError`, or a Play->Stop blip where no game exe appears (use `steam-proton-launch-fixes`); native crash in a Wine builtin at one fixed action (use `wine-app-crash-fixes`).

## Procedure

### 1. Read the game's OWN log, not the user's summary
Steam's `console-linux.txt` only records process start/stop for a running game; the fault has to come from inside the game. Find the install dir from `appmanifest_<APPID>.acf` (`installdir`), the library from `libraryfolders.vdf`, and the prefix at `compatdata/<APPID>/pfx/drive_c/users/steamuser/`. Game logs usually sit in `<installdir>/logs/` (current-session file plus a rolling history) and in `Documents/My Games/<Game>/` inside the prefix (settings ini, crash dumps).

For Path of Exile 2 paths, settings keys and exact log lines see `references/path-of-exile-2.md`.

### 2. Classify the exit before changing anything
Read the last ~30 lines of the current-session log and match its timestamps against what the user says they did:
- No error line, ends with a clean-shutdown line (PoE2: `Closing game gracefully`): the game exited normally (window closed, quit key, OK on a dialog). Not a crash; a title-screen Esc counts as a quit. Ask what the user actually saw before blaming the game.
- Watchdog/stall line (PoE2: `[CRIT] Deadlock detected with timeout 15000ms; no running graph` or `running graph nodes: <list>`): the engine's own watchdog force-crashed a stalled process. A node list names what was still pending (texture/UI upload nodes = the first heavy scene load). A node list containing `Present` is the exception: it never recovers and the client keeps its X input grab, so the screen looks dead and the user has to hard power-off. Handle it as the Present-deadlock case (step 10).
- Process gone and the log stops without a `Closing...` line: read the kernel OOM record before calling it a crash. `journalctl -b -1 -k | grep -i "out of memory"` / `dmesg -T`: a long PoE2 session reached ~13 GB anon-rss on a 24 GB host and was OOM-killed (`Out of memory: Killed process <pid> (Main)`); the game log simply stops and Steam's `content_log.txt` records `AppID <id> state changed : Fully Installed,` at that minute.
- Crash dump beside the log (PoE2: `PoE-<epoch>-<pid>.dmp.txt`): holds `Exception Code=...`, `ExtraData`, `Renderer`, `GPUName`, `VRAM`, `Uptime`. `Code=0xE06D7363` with `Deadlock detected` is the watchdog path.
- Resource warning earlier in the same session (PoE2: `[WARN] [TEXTURE] Insufficient VRAM`): the GPU memory budget was already spent at the menu, so treat the crash as low-VRAM bound. See who else holds VRAM: `nvidia-smi --query-compute-apps=pid,process_name,used_memory --format=csv` plus the `Processes` table in `nvidia-smi` (Xorg, games, browser/Electron apps and renpy apps all show there on a 4 GB card).
- `ErrorDeviceLost` or a pipeline-creation failure storm right after it: the GPU device reset, usually the same VRAM ceiling.
- Process alive, window present, screen black, session log silent after its last normal scene line (no deadlock line, no dump, GPU near idle): nothing crashed; the newest graphics option renders black. Revert the most recent display or upscaler change (`upscale=DLSS` black-screened PoE2's menu on DX12; `upscale=FSR` restored it) and relaunch.

### 3. Flip ONE recorded lever per launch, then verify from the new session log
Game settings live in the prefix (ini for PoE2); each launch writes a fresh session log. Keep a list of every lever already tried (renderer, texture quality, multithreading, upscale) so the state is known on the next attempt. Reaching the menu proves nothing: the change only counts when the new session's log shows the old warning/deadlock line absent at the action that used to kill it.

Launch through the running Steam client as a tracked background process, never `nohup`/`setsid`: `DISPLAY=:0 /usr/games/steam -applaunch <APPID>` (the Steam binary is not in the agent shell's PATH); detached form from a shell that may end: `systemd-run --user --unit=<name> --collect --setenv=DISPLAY=:0 --setenv=XAUTHORITY=$HOME/.Xauthority --setenv=DBUS_SESSION_BUS_ADDRESS=unix:path=/run/user/1000/bus /usr/games/steam steam://rungameid/<APPID>`. Startup can be slow: 1-2 minutes from Steam's "App Running" line to the game's own log opening, then a first DirectX12 boot under vkd3d can spend about a minute in device and Streamline init before the menu shows, so do not call a silent start a hang before ~2 minutes. Then re-read the new session log.

### 4. When the game is VRAM-bound
On a 4 GB card the engine's own budget is the ceiling and the menu alone can log `Insufficient VRAM`. Levers to try, one per launch: lowest texture quality, a cheaper upscale preset (PoE2 `upscale_quality=Performance` renders at lower internal resolution) and the other renderer (Vulkan <-> DirectX12). Tell the user plainly that the card is at its limit and ask them to close other GPU apps while testing.

`engine_multithreading_mode=disabled` is not a free lever. It serializes the engine onto one core: `Main` runs at 90-100% CPU while every worker thread (`HIGH*`, `MEDIUM*`) sits at 0%, the GPU idles at 12-37% util and PoE2 town drops to ~15 FPS. It is the community deadlock workaround, not a fix: deadlock CRIT lines have shown up with multithreading both on and off. If an earlier attempt left multithreading off, re-enable it and relaunch before judging any performance.

### 5. Restart Steam cleanly when changing launch options
Steam rewrites `localconfig.vdf` on exit, so edit it only while Steam is shut down:
- Quit: `DISPLAY=:0 /usr/games/steam -shutdown`, then wait until the `steamrt64/steam` and `steamwebhelper` processes are gone. A wait loop like `pgrep -f "steamrt64/steam "` never exits: the pattern matches its own wrapping `bash -c` command line. Filter the wrapper out (`pgrep -af "steamwebhelper|steamrt64" | grep -v "bash -c"`) or use the plain process name.
- Launch options live in `~/.steam/debian-installation/userdata/<steamid>/config/localconfig.vdf`, inside the `"apps"` section, in the per-app block: insert `"LaunchOptions" "<VAR>=... %command%"` on the line right after that app block's opening `{`. Back the file up first; verify after Steam restarts with `grep -n LaunchOptions localconfig.vdf`.
- Restart Steam detached from the agent's worker cgroup, not as a background shell job (those live in the ~4 GB hermes-worker cgroup and die with the turn): `systemd-run --user --unit=steam-relaunch-<tag> --setenv=DISPLAY=:0 --setenv=XAUTHORITY=/home/attila/.Xauthority /usr/games/steam`. Wait ~25 s for the main window/`steamwebhelper`, then `steam -applaunch <APPID>` as in step 3.
- Proof the options took effect: `tr '\0' '\n' < /proc/<game pid>/environ | grep <VAR>`, with the game pid from `pgrep -f "^S:.*<Game>.exe"`.

### 6. A "laggy" report is often the server hop, not frame rate
Before touching graphics, get the address the game actually played on and ping it from this host. PoE2 logs `Connecting to instance server at <ip>:<port>` in the session log; `Abnormal disconnect: An unexpected disconnection occurred.` is a dropped connection. Do not judge latency by the login hostname: `dal.login.pathofexile2.com` is Cloudflare anycast (5 ms here) while the instance server measured 254 ms. If RTT is in the hundreds, fix the gateway first, then re-ping the IP from the new session log. Only after the hop is sane tune V-Sync, dynamic resolution, upscaler and textures.

### 7. When it is the disk, not the GPU or the network
Signs: zone loads 60-300 s (PoE2 logs `[LOADING SCREEN] (<Area>) Duration = <n> seconds`), a "black screen" that turns out to be the loading screen, hitches while textures stream, and the install on an external USB or 5400 rpm drive. Measure the hardware before touching another graphics option:

```bash
lsblk -d -o NAME,ROTA,TRAN,SIZE,MODEL    # ROTA=1 + TRAN=usb = external spinning disk
lsusb -t | grep -i mass                  # 480M = USB 2.0 link, 5000M/10000M = SuperSpeed
time dd if="<one big game file>" bs=1M count=300 iflag=nocache | wc -c   # cold read; iflag=direct is ignored on ntfs-3g
```

- Link at 480M: replug to a blue USB 3 / USB-C port (the bridge is usually USB 3 capable). A 5 TB HDD went 15.6 -> 111-120 MB/s on clean files after this.
- Drive reads another game's big files at 100+ MB/s but this game's files at 20-40 MB/s, SMART clean: the install is fragmented (ntfs-3g has no defrag tool). Fix by rewriting it with the same-library rename + rsync procedure.
- Prove which GPU renders before tuning it: `nvidia-smi --query-compute-apps=pid,process_name,used_memory --format=csv,noheader`, the settings ini's `adapter_name` (PoE2: `NVIDIA-G0`), and `nvidia-smi --query-gpu=utilization.gpu,power.draw,clocks.sm --format=csv`. Low util at idle clock = the GPU is not the bottleneck.
- The rewrite recipe, the live disk-stat measurements and the persistent Mint tuning stack (GameMode, MangoHud, NTSYNC, BFQ + readahead, sysctl, zram) are in `references/storage-and-disk-bottlenecks.md`.

### 8. A "laggy" report after a fix: check per-thread CPU first
Find the game process (`pgrep -x Main` — Wine/Proton `comm` is `Main`) and read its threads: `top -H -b -n1 -p <pid> | sed -n '7,16p'`. `Main` at 90-100% CPU with every `HIGH*`/`MEDIUM*` worker at 0%, and `nvidia-smi` showing the GPU at 12-37% util with headroom, means the engine is serialized onto one core (PoE2: `engine_multithreading_mode=disabled` in the ini) — ~15 FPS whatever the GPU does; with multithreading on a `MEDIUM` worker went to 80%. Re-enable, restart, confirm the workers go busy before tuning anything else. On a hybrid NVIDIA laptop MangoHud's `GPU 0%` line is an artefact: it reads `/sys/class/drm/card*/device/gpu_busy_percent`, which neither the i915 iGPU nor the NVIDIA proprietary driver exposes, so it always prints 0% — the real reading is `nvidia-smi --query-gpu=utilization.gpu,memory.used,power.draw,clocks.gr`.

### 9. "Still laggy" after the frame-rate levers: check focus, contention and thermals
The game-side levers can all be right and the report still stands. Measure before changing another setting:

- **Focus first.** `DISPLAY=:0 xdotool getactivewindow getwindowname` and the session log's `[WINDOW] Lost focus / Gained focus` lines. PoE2 ships `background_framerate_limit=30` with `background_framerate_limit_enabled=true`, so an alt-tabbed game (user typing in Hermes or a browser) is capped at 30 FPS on purpose. A MangoHud reading of ~26-30 taken while another window is active is not a gameplay number, and a screenshot taken then shows the other window. Only judge FPS while the game itself is the active window.
- **Then system contention.** `top -b -n2 -d2` (read the SECOND snapshot: `ps`'s `%CPU` column is a lifetime average and says nothing about what is hot now), the `/proc/stat` `cpu ` line delta for total busy %, and `sensors | grep -E "Package id|Core"`. Reference from this laptop: with PoE2 in the background at its 30 FPS cap `Main` still ran ~300% CPU, and adding MAS-MAICA `DDLC` (~110%, one full core plus its stockfish), steamwebhelper (~45%), the Hermes Electron + agent (~50%) and cinnamon+Xorg+glava (~40%) pushed total CPU to 91% busy and the package to 87-91 °C with fans at 6.2k RPM. At that point the GPU is not the bottleneck: name the hogs to the user, ask them to close the non-essentials while playing, and note that windowed mode also pays the Cinnamon compositor (real fullscreen bypasses it).

### 10. The `Present` deadlock: the freeze that eats the desktop
`Deadlock detected with timeout 15000ms; running graph nodes: Present` is the one watchdog line that never recovers: `Present` never returns, `Client.txt` ends on that line (no dump, no graceful-close line), and the client keeps its X input grab, so the screen is black and ignores keyboard and mouse until a hard power-off. It is a known game-side bug (Windows players log the same line); under vkd3d-proton it is a GPU page fault from a texture the game freed while a descriptor still referenced it — a 4 GB card with constant `Insufficient VRAM` eviction churn makes it likelier. No setting removes it, so arm against it:

- Ship `scripts/poe2_present_deadlock_watch.sh` as a user unit: it tails `Client.txt`; on the `Present` line it sleeps 20 s, and if the log byte size did not move and the last lines hold no `Recovered from deadlock`, it appends to `~/poe2_freeze_watch.log` and runs `pkill -9 -f "PathOfExileSteam[.]exe"` so the desktop comes back. Write `~/.config/systemd/user/poe2-freeze-watch.service` with `ExecStart=<absolute path to the script>`, `Restart=always`, `RestartSec=2`, `WantedBy=default.target`, then `systemctl --user daemon-reload; systemctl --user enable --now poe2-freeze-watch.service`; `systemctl --user is-active` must read `active`.
- `chmod +x` the script: a mode-644 file leaves the unit flapping with `status=203/EXEC` and `is-active` stuck on `activating`. Test the logic before trusting it: copy the log to a scratch path, run `POE2_LOG=<copy> POE2_WATCH_LOG=<tmp> bash <script>`, append a fake `... [CRIT Client N] Deadlock detected with timeout 15000ms; running graph nodes: Present` line to the copy, and expect `killing game` in the watch log ~20 s later.
- Give the user an escape hatch for any freeze the watchdog misses: Ctrl+Alt+F3, log in on the text console, `pkill -9 -f PathOfExileSteam`, Ctrl+Alt+F1.
- After their forced power-off check damage cheaply: `journalctl -b -p err` and `dmesg -T | grep -i -E "error|corrupt|orphan"`. Journald flagging its own journal `corrupted or unclean` is expected; a filesystem error is not.

## Pitfalls
- `Failed to open LMDB environment ... Error: Access denied` in PoE logs is a Wine limitation (an oversized `MEM_RESERVE` view in `NtMapViewOfSection` fails; the game falls back to its file cache). Not a permissions bug: do not chmod/owner-fix it.
- NVIDIA's driver shader disk cache (`~/.cache/nvidia/GLCache`) defaults to a 1 GiB limit and the driver wipes it at launch once a session crosses it, so long PoE sessions come back cold every launch. Durable fix: `__GL_SHADER_DISK_CACHE_SIZE=21474836480` and `__GL_SHADER_DISK_CACHE_SKIP_CLEANUP=1` in `~/.config/environment.d/*.conf` and `~/.profile` (plus `systemctl --user set-environment` for the running session). Those reach newly started apps only after the next login, so for the current session ALSO put the same pair in the game's Steam launch options (step 5). Verify from the running game's `/proc/<pid>/environ`. Check the cache with `stat -c %w ~/.cache/nvidia/GLCache/*/*/*.bin`: a file birth time equal to a launch time means the cache was wiped.
- A desktop Steam game can think it is on a Steam Deck (`SteamdeckSettingsInit ... running on steamdeck: 1`), re-apply Steam Deck display defaults and draw gamepad "A" button prompts with no controller present. Benign; explain it to the user instead of hunting for a phantom controller. Point them at the game's own Options for input method (PoE2: Options > Input > Input Method > Mouse & Keyboard or WASD); it is still the Windows PC build under Proton, not a console version to replace.
- `Client.txt` accumulates several sessions while `LatestClient.txt` is the current one; check the session's `LOG FILE OPENING` marker before reading a fault as fresh.
- Steam overlay `gameoverlayrenderer.so ... wrong ELF class` lines and PoE's `Failed to preload UI assets, UI::Core is not initialised yet` / `Empty font file (typeface = ). Skipping...` appear every startup; ignore them.
- The settings ini is a snapshot the game rewrites on every graceful exit, including options the user changed in its menus; edits made while the game is running are overwritten at exit. Close the game first (`pkill -TERM -f "^S:.*<Game>.exe"`), edit, and re-read the file after each session: upscale, resolution, V-Sync, input mode or gateway may now hold the user's values, not yours.
- The `pgrep -f` self-match from step 5 is not limited to the Steam wait loop: any pattern typed into an agent shell also matches the wrapping `bash -c` command line, so `pgrep -f PathOfExileSteam.exe` reports a running game while only the wrapper exists. Use the bracket trick (`pgrep -f "[P]athOfExileSteam.exe"`), or `nvidia-smi --query-compute-apps`, and distrust old PIDs.
- Wine/Proton game processes report `comm` = `Main` (Sober does too), so `ps -eo comm | grep -i <exe>` finds nothing while the game runs. Confirm with `nvidia-smi --query-compute-apps` plus the game's own log mtime/tail.
- On ntfs-3g the mount is fstype `fuseblk` and the daemon shows as `mount.ntfs` (not `ntfs-3g`); `/proc/mounts` escapes spaces in the path as `\040`, so `grep "<folder name>" /proc/mounts` silently finds nothing.
- Deleting the old `.rewritesrc` copy with `rm -rf` (63k small files on ntfs-3g) pins the disk at 98% util and starves a relaunch that starts seconds later (Steam launch sat >2 min before the game log opened). Never chain a big delete to a "game exited" watcher; if an `rm -rf` of the install is running while the disk is needed, `kill -STOP <pid>` it and `kill -CONT` later.
- To look at the screen yourself: `DISPLAY=:0 gnome-screenshot -f /tmp/x.png`, then PIL mean/max (pure black = mean 0, max <= 4); ImageMagick `import` is not installed and `xwd -id` on a vkd3d window can return a stale frame (use the full-screen shot). If the user is typing in Hermes, the screenshot shows Hermes in front of the game, not the game.

## Related
- `steam-proton-launch-fixes` — the game never starts (prefix setup, external NTFS drives).
- `wine-app-crash-fixes` — native crash inside a Wine builtin at a fixed action.
- `wine-game-modding` — modded Windows games under Wine.
