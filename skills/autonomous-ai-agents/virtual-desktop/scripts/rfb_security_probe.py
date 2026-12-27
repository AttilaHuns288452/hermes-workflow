#!/usr/bin/env python3
"""Print the RFB security types a VNC server offers (no viewer needed).

Usage: rfb_security_probe.py HOST PORT
Types: 1=None, 2=VncAuth, 19=VeNCrypt. A password-protected vdesk VNC
answers [19, 2] and must never list 1.
"""
import socket
import sys


def probe(host: str, port: int) -> list[int] | str:
    s = socket.create_connection((host, port), timeout=5)
    try:
        ver = s.recv(12)
        s.sendall(ver)
        n = s.recv(1)[0]
        if n == 0:
            ln = int.from_bytes(s.recv(4), "big")
            return "refused: " + s.recv(ln).decode(errors="replace")
        return list(s.recv(n))
    finally:
        s.close()


if __name__ == "__main__":
    print("security types", probe(sys.argv[1], int(sys.argv[2])))
