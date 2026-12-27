---
name: wine-app-crash-fixes
description: Use when a Windows app under Wine crashes at a fixed action.
version: 1.0.0
author: Hermes
license: MIT
metadata:
  hermes:
    tags: [wine, linux, crash, winmm, dll-patch]
    related_skills: [wine-game-modding, linux-gui-automation]
---

# Wine App Crash Fixes

## When to Use
- A Windows app runs under Wine, then dies with a native `0xC0000005` at one repeatable action (login, connect, open window).
- The app's own log or config offers no fix, and the crash is inside a Wine builtin module.

For mod-loader and game-version crashes, use `wine-game-modding` instead. For a Steam/Proton game that never starts (e.g. prefix setup `OSError` on an external NTFS library, `dosdevices/c:` symlink EINVAL), use `steam-proton-launch-fixes` instead.

## Procedure

### 1. Get the native stack, not the app log
Run the exe from a terminal and capture stderr. The .NET unhandled-exception block names the exact module:

```
DISPLAY=:0 WINEDEBUG=+winmm wine "<app>.exe" > /tmp/app.log 2>&1
```

Native crashes surface as `Fatal error.` + `0xC0000005` + a managed stack. From the topmost frame decide: app bug (fix in config or settings) vs Wine builtin (`winmm`, `uxtheme`, `comctl32`...). The app's own log usually stops before the fault, so it looks like a silent death.

The ATAS-written case: `Interop+WinMM.PlaySound` -> `System.Media.SoundPlayer.LoadAndPlay` from a `Init()` after successful login. The WAV parse trace ends at `wBitsPerSample=16` with `cksize=0x24` (header only, no `data` chunk) then access-violates. Not a credentials problem, not the sound-file setting (`IsEnabled:false` does NOT stop it, the sound is played unconditionally), and not the audio driver (`Audio=` empty still crashes).

### 2. Never disable Wine's drivers to fix a parse bug
The fault is in Wine's own parser before the driver is reached. Blanking `HKCU\Software\Wine\Drivers\Audio` and switching `winepulse` -> `winealsa` change nothing.

### 3. Patch the builtin DLL, but patch the RIGHT copy
Wine ignores a `DllOverrides` native copy of a builtin in most cases, and `WINEDLLPATH` alone does not beat `builtin` resolution for `winmm`:
- `HKCU\Software\Wine\DllOverrides` `winmm=native` -> next crash is `0xc06d007e` (CLR fails on a native winmm).
- `WINEDLLPATH=<dir-with-winmm>` -> trace still shows `Loaded ... builtin`.
- Wine 9 (`/usr/lib/wine/wine64`) cannot run a .NET 10 app and a mixed run REBUILDS the prefix, silently reverting the DLL you patched.

Working path: **a private copy of the whole Wine tree**, so the builtin lookup hits YOUR file.

```bash
mkdir -p ~/.local/share/atas-wine && cp -r /opt/wine-staging/{lib,share,bin} ~/.local/share/atas-wine/
```

Patch the export thunk of the offending function in `<tree>/lib/wine/x86_64-windows/winmm.dll`. Find RVAs with `winedump -j export winmm.dll` (offsets MOVE between Wine builds, so never hardcode). Replace the function body with `xor eax,eax; ret` (`31 c0 c3`), preserving the leading `endbr64` (`f3 0f 1e fa`) if present:

```python
import struct
p='winmm.dll'; d=bytearray(open(p,'rb').read())
pe=struct.unpack_from('<I',d,0x3c)[0]
nsec=struct.unpack_from('<H',d,pe+6)[0]; opt=pe+24
so=opt+struct.unpack_from('<H',d,pe+20)[0]
secs=[struct.unpack_from('<IIII',d,so+i*40+8) for i in range(nsec)]  # vs,rva,rawsz,raw
r2o=lambda rva: next(raw+(rva-va) for va,vs,rawsz,raw in secs if va<=rva<va+max(vs,rawsz))
for rva in (0xAE10, 0xAE20):          # PlaySound, PlaySoundW from winedump
    o=r2o(rva); d[o+4:o+7]=b'\x31\xc0\xc3' if d[o:o+4]==b'\xf3\x0f\x1e\xfa' else b''
    if d[o:o+4]!=b'\xf3\x0f\x1e\xfa': d[o:o+3]=b'\x31\xc0\xc3'
open(p,'wb').write(d)
```

Verify the bytes changed, then launch with the private tree:

```bash
WINEPREFIX=~/.wine WINEDLLPATH=~/.local/share/atas-wine/lib/wine ~/.local/share/atas-wine/bin/wine "C:\\...\\app.exe"
```

Wrap it in `~/.local/bin/<app>` and point the `.desktop` `Exec=` at that wrapper. Note Cinnamon's `gtk-launch`/`xdg-open` on a `.desktop` file may just open a text editor in the agent shell; launch the wrapper directly to verify.

### 4. Verify the ACTION, not just startup
Restart, perform the exact action that crashed, then confirm from the app's log (`User successfully logged in` / the next init phase) plus a real screenshot. Startup success proves nothing: the crash lives at the action.

## Pitfalls
- A mixed-architecture run (Wine 9 then Wine 11) triggers a prefix rebuild that reverts hand-patched prefix DLLs. Patch the tree under `/opt`, or the private copy, not the prefix copy.
- `WINEDEBUG=+loaddll` with `grep -i winmm` is the definitive check for which module is loaded (`builtin` vs native path).
- A stale Wine crash dialog ("Program Error", "Wine Debugger") from an older run reads as a fresh failure in screenshots. Close them before each round.
- Do not conclude from the app log's last line: it flushes before the native fault.
- A one-off application of this fix is a session state; the private tree and wrapper persist. Re-apply the DLL patch after `apt upgrade wine-staging` by re-running the patch against the new RVAs.

## Related
- `wine-game-modding` — mods, load order, game crash signatures.
