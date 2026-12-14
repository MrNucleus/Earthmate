"""Start the local DeepSeek reader. Use --probe for an optional paid test."""
import os
import socket
import sys
import warnings
from getpass import GetPassWarning, getpass
from http.client import HTTPException
from urllib.error import HTTPError

import uvicorn

from assist import DATA
from main import Selection, app
from provider import generate


def reserve_port():
    for port in (8001, 18001, 0):
        sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        try:
            sock.bind(("127.0.0.1", port))
            sock.listen(128)
            sock.setblocking(False)
            return sock
        except OSError:
            sock.close()
            if port == 0:
                raise
            print(f"Port {port} unavailable. Trying another local port.")


def run():
    with reserve_port() as sock:
        serve(sock)


def serve(sock):
    port = sock.getsockname()[1]
    if not sys.stdin.isatty():
        raise SystemExit("Open an interactive terminal to enter the key.")
    with warnings.catch_warnings():
        warnings.simplefilter("error", GetPassWarning)
        key = getpass("DeepSeek API key (hidden): ").strip()
    if not key or not key.isascii() or any(c.isspace() for c in key):
        raise SystemExit("Invalid key format.")
    os.environ.update(EARTHMATE_BASE_URL="https://api.deepseek.com",
                      EARTHMATE_MODEL="deepseek-flash", EARTHMATE_API_KEY=key)
    try:
        if "--probe" in sys.argv:
            probe = Selection(courseId="microeconomics", chapterId="opportunity-cost",
                              paragraphId="P05", selectedText=DATA["P05"]["text"], language="en", task="explain")
            try:
                result = generate(probe)
            except HTTPError as exc:
                raise SystemExit(f"DeepSeek HTTP {exc.code}. Check key, balance or rate limit.") from None
            except (OSError, HTTPException):
                raise SystemExit("Connection failed. Check network and retry.") from None
            except (ValueError, KeyError, TypeError, IndexError):
                raise SystemExit("Model response or references failed validation.") from None
            print("P05 full paragraph OK (source=ai).")
            print(result["result"]["explanation"])
        print(f"Reader: http://127.0.0.1:{port}/#read/econ", flush=True)
        config = uvicorn.Config(app, host="127.0.0.1", port=port)
        uvicorn.Server(config).run(sockets=[sock])
    finally:
        os.environ.pop("EARTHMATE_API_KEY", None)


if __name__ == "__main__":
    run()
