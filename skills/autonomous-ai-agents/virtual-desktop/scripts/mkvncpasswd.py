#!/usr/bin/env python3
"""Create a TigerVNC obfuscated password file without tigervnc-tools.

Usage: mkvncpasswd.py [password]
Writes ~/.vnc/passwd (mode 0600) and prints the plaintext password.
With no argument it generates a random 8-char VncAuth password (1-8 ASCII
chars allowed; VncAuth truncates at 8). Needs openssl with the legacy
provider (DES-ECB) and the vncserver wrapper only calls tigervncpasswd when
this file is missing, so a pre-made file starts without tigervnc-tools.
"""
import os
import secrets
import subprocess

FIXED = bytes([23, 82, 107, 6, 35, 78, 88, 7])
REV = bytes(int(f"{b:08b}"[::-1], 2) for b in FIXED)
ALPHA = "ABCDEFGHJKLMNPQRSTUVWXYZ23456789"


def make(pw: str) -> bytes:
    if not (1 <= len(pw) <= 8 and pw.isascii()):
        raise ValueError("VncAuth passwords are 1-8 ASCII characters")
    out = subprocess.run(
        ["openssl", "enc", "-des-ecb", "-nopad", "-K", REV.hex(),
         "-provider", "legacy", "-provider", "default"],
        input=pw.ljust(8, "\0").encode(), capture_output=True, check=True).stdout
    assert len(out) == 8, out
    return out


if __name__ == "__main__":
    pw = os.sys.argv[1] if len(os.sys.argv) > 1 else "".join(
        secrets.choice(ALPHA) for _ in range(8))
    path = os.path.expanduser("~/.vnc/passwd")
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "wb") as f:
        f.write(make(pw))
    os.chmod(path, 0o600)
    print(path, "written (0600)")
    print("PASSWORD:", pw)
