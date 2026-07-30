#!/usr/bin/env python3
"""
Tiny HTTPS static server for the AR Ruler app.

WebXR requires a secure context (HTTPS) on real devices — plain http:// is
blocked for camera-based AR except on `localhost`. To test on your phone over
your local Wi-Fi you therefore need HTTPS, so this script generates a
self-signed certificate on first run and serves the folder over it.

Usage:
    python serve.py                 # serves this folder on https://0.0.0.0:8443
    python serve.py --port 9000
    python serve.py --http          # plain HTTP (only useful via localhost)

Then, on your Android phone (Chrome) connected to the same Wi-Fi, open:
    https://<your-computer-LAN-IP>:8443
Accept the self-signed certificate warning ("Advanced -> Proceed").

If self-signed certs are a hassle, a quick public HTTPS tunnel also works, e.g.:
    npx localtunnel --port 8443    (or ngrok, cloudflared, etc.)
"""
import argparse
import http.server
import os
import socket
import ssl
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
CERT = HERE / ".dev-cert.pem"
KEY = HERE / ".dev-key.pem"


def lan_ip() -> str:
    """Best-effort local network IP for the 'open this on your phone' hint."""
    try:
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        s.connect(("8.8.8.8", 80))
        ip = s.getsockname()[0]
        s.close()
        return ip
    except Exception:
        return "127.0.0.1"


def ensure_cert() -> bool:
    if CERT.exists() and KEY.exists():
        return True
    print("Generating self-signed certificate for HTTPS…")
    try:
        subprocess.run(
            [
                "openssl", "req", "-x509", "-newkey", "rsa:2048", "-nodes",
                "-keyout", str(KEY), "-out", str(CERT),
                "-days", "365", "-subj", "/CN=ar-ruler.local",
                "-addext", "subjectAltName=IP:%s,DNS:localhost" % lan_ip(),
            ],
            check=True,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
        )
        return True
    except (subprocess.CalledProcessError, FileNotFoundError):
        print("  ! Could not generate a cert (is `openssl` installed?).")
        print("  ! Falling back to plain HTTP — AR will only work via localhost.")
        return False


def main() -> None:
    ap = argparse.ArgumentParser(description="Serve the AR Ruler app.")
    ap.add_argument("--port", type=int, default=8443)
    ap.add_argument("--http", action="store_true", help="serve plain HTTP (localhost only)")
    args = ap.parse_args()

    os.chdir(HERE)

    class Handler(http.server.SimpleHTTPRequestHandler):
        def end_headers(self):
            self.send_header("Cache-Control", "no-store")
            super().end_headers()

        def log_message(self, fmt, *a):
            sys.stderr.write("  %s\n" % (fmt % a))

    httpd = http.server.HTTPServer(("0.0.0.0", args.port), Handler)

    use_https = not args.http and ensure_cert()
    scheme = "http"
    if use_https:
        ctx = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
        ctx.load_cert_chain(certfile=str(CERT), keyfile=str(KEY))
        httpd.socket = ctx.wrap_socket(httpd.socket, server_side=True)
        scheme = "https"

    ip = lan_ip()
    print("\n  AR Ruler is serving 📏")
    print("  ─────────────────────────────────────────")
    print(f"  On this machine : {scheme}://localhost:{args.port}")
    print(f"  On your phone   : {scheme}://{ip}:{args.port}")
    if use_https:
        print("  (accept the self-signed certificate warning on the phone)")
    else:
        print("  (HTTP mode: AR only works via localhost, not the phone URL)")
    print("  ─────────────────────────────────────────")
    print("  Ctrl+C to stop.\n")

    try:
        httpd.serve_forever()
    except KeyboardInterrupt:
        print("\n  Stopped.")


if __name__ == "__main__":
    main()
