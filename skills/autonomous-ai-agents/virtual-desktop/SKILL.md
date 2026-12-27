---
name: virtual-desktop
description: Use when agents must click/type off the user's screen.
version: 1.0.0
author: Hermes Agent
license: MIT
metadata:
  hermes:
    tags: [gui, x11, automation, isolation]
    related_skills: [computer-use, linux-gui-automation, vm-guest-driving]
---

# Virtual Desktop (isolated GUI automation)

Run GUI apps and synthetic input on a private X display (`:99`) so nothing appears on, or steals input from, the user's real desktop (`:0`). Built for the "agent needs to click a button while I'm gaming" case.

## When to Use

- The user is playing or working and a task needs GUI clicks, typing, or app windows.
- You need screenshots of an app without capturing the user's screen.
- Testing a desktop app in a clean session.

Not for: GPU/3D work (Xvfb and TigerVNC are both software-rendered), anything that must act inside the user's already-open windows, or browser work (use headless `browser_exec`, which never opens a visible window).

If the task needs a real WM/dialogs/session bus, use the TigerVNC + XFCE path below instead of bare Xvfb.

## Tool

`vdesk` (in `~/.local/bin`) wraps Xvfb + xdotool + ffmpeg:

```bash
vdesk start                      # Xvfb :99 at 1920x1080x24
vdesk run xmessage -geometry 500x200+100+100 "hello"
vdesk windows                    # visible windows on :99
vdesk shot /tmp/v.png            # screenshot of the virtual screen
vdesk click 400 300              # move+click INSIDE :99 only
vdesk type "hello"               # type into the focused window
vdesk key ctrl+s                 # key combo
vdesk stop                       # kill display + every app on it
```

Override with `VDESK_DISPLAY` / `VDESK_GEOM`. State lives in `~/.vdesk` (xvfb pid + launched pids).

## Procedure

1. `vdesk status`; start it if down.
2. Launch the target app with `vdesk run <app> ...`. Give it a `-geometry` so its position is known.
3. `vdesk shot` and inspect the PNG (vision/size) before clicking. Coordinates are absolute in the virtual screen.
4. Click, type, screenshot again to confirm the state changed. Do not assume a click landed.
5. `vdesk stop` when finished; a leftover Xvfb holds memory and a port.

## XFCE over TigerVNC (`vdesk start --vnc`)

When `vdesk`/Xvfb isn't enough (dialogs, focus, GTK apps needing a WM/session bus), use the VNC backend on the same display (`:99`, `VDESK_BACKEND=vnc` env also works):

```bash
vdesk start --vnc          # TigerVNC + XFCE on :99, VNC port 5999
vdesk shot /tmp/x.png      # run/click/type/key/windows/shot all unchanged
vdesk stop                 # also runs `vncserver -kill`
# raw probes need the pinned auth file:
DISPLAY=:99 XAUTHORITY=$HOME/.vdesk/xauthority wmctrl -m   # expect Name: Xfwm4
```

`~/.vnc/xstartup` drives `dbus-launch --exit-with-session` + `xfsettingsd xfdesktop xfwm4 xfce4-panel xfce4-terminal vncconfig -nowin` (no `xfce4-session` package, so `startxfce4` does not exist; don't try it). `vdesk stop` returns a second or two before the `dbus-launch` shim finishes exiting; harmless, it self-reaps.

Auth and reachability are decided by one file:

- `~/.vnc/passwd` present (mode 0600): VncAuth + `-localhost no`, listens on `0.0.0.0:5999`. RFB handshake offers types `[19, 2]` (VeNCrypt, VncAuth), never `1` (None).
- Absent: loopback only + `-SecurityTypes None`.
- Create/change the password with `tigervncpasswd` (package `tigervnc-tools`), or generate the obfuscated file directly with `scripts/mkvncpasswd.py [password]` (openssl legacy DES; the vncserver wrapper calls `tigervncpasswd` only when the file is missing, so a pre-made 0600 file starts without `tigervnc-tools`).

LAN/phone access is a two-part gate: the server binds `0.0.0.0` with password auth, and ufw (default input DROP) needs `sudo ufw allow from <lan-subnet> to any port 5999 proto tcp`. Same-host and loopback connects pass without the ufw rule, so they prove nothing about remote reachability. Take the subnet/IP from live `ip -4 -br addr` (DHCP, can change). Viewers: `xtigervncviewer` (`tigervnc-viewer`), or Remmina **plus** `remmina-plugin-vnc` (Remmina only *recommends* the plugin; `remmina` alone has no VNC protocol). Connect as `host::5999` — double colon is the port form, `host:5999` is parsed as display number. Current box state (2026-12-17): `tigervnc-tools`, `tigervnc-viewer`, `remmina` + `remmina-plugin-vnc` installed; rule `ufw allow from 192.168.1.0/24 to any port 5999 proto tcp comment 'vdesk VNC'` applied (sudo journal confirms; live table needs root); `vdesk-vnc.service` enabled + active on `0.0.0.0:5999`.

`~/.config/systemd/user/vdesk-vnc.service` (enabled, `Type=oneshot` + `RemainAfterExit=yes`) runs the same thing from the user manager: `systemctl --user start|stop|restart vdesk-vnc.service`. It lives in `user@1000.service/app.slice`, outside the Hermes worker cgroup (~4GB cap), so use it for long sessions instead of launching from a tool shell. While the unit is enabled do not mix raw `vdesk start/stop` with it — restart through systemd; a manual `vdesk stop` leaves the unit `active (exited)`.

Verify headless without taking the user's screen: start a throwaway `Xvfb :98`, run `xtigervncviewer -SecurityTypes VncAuth -PasswordFile ~/.vnc/passwd 127.0.0.1::5999` on it, grab `:98` with ffmpeg. Correct password logs `Choosing security type VncAuth(2)` and the frame shows the XFCE panel + terminal; wrong password logs `Authentication failure` with `0 rects`. `scripts/rfb_security_probe.py HOST PORT` prints the offered RFB security types with no viewer at all.

- Footprint ~790MB RSS (Xtigervnc ~106 + XFCE ~684).
- Software-rendered (no GL): no Blender, games, GPU Electron, or smooth video. Browser work stays headless `browser_exec`.
- If a step is root-only (package install, ufw rule) and sudo is password-gated in the tool shell, finish every user-level step and verify what you can headless, then hand the user ONE paste-ready command (installs + ufw rule joined with `&&`) instead of stalling.

## Pitfalls

- Without a window manager, windows open unmanaged at their requested geometry. That is fine for clicks; if you need dialogs to stack normally, `vdesk run openbox` first (if installed).
- Xvfb has no GPU: Chromium/Electron apps may need `--disable-gpu`; games and Blender will not run there.
- `computer_use` (cua) targets the DISPLAY of the gateway process, which is `:0`. Do NOT use it expecting isolation. If you truly need the tool against `:99`, a second Hermes gateway would have to run with `DISPLAY=:99`; `vdesk` is the cheaper path.
- Never set `DISPLAY=:0` in an automation command. The whole point is that `:0` is the user's.
- Screenshots of `:99` may be black until an app maps a window; that is not a failure.
- `xdotool type` sends keys to the focused window; click the target first if focus is unclear.
- `vdesk` pins `XAUTHORITY=$HOME/.vdesk/xauthority` for all its own commands, but tool shells otherwise carry no `XAUTHORITY` while the systemd user manager exports its own (`/tmp/xauth_*`). Raw `DISPLAY=:99 wmctrl/xdotool/xdpyinfo` against a VNC desktop started under systemd then fails `Invalid MIT-MAGIC-COOKIE-1 key`. Always go through `vdesk` subcommands or set `XAUTHORITY=$HOME/.vdesk/xauthority` on the raw command.
