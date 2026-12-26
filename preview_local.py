"""Open the private photo review in the local Django site, never in production."""

import hashlib
import os
import secrets
import subprocess
import sys
import time
import webbrowser
from pathlib import Path
from urllib.request import urlopen

URL = "http://127.0.0.1:8000/local-preview/"


def ready():
    try:
        with urlopen(URL, timeout=3) as response:
            return response.url == URL and b"local-preview.js" in response.read()
    except OSError:
        return False


def ticket_url():
    token = secrets.token_hex(32)
    ticket = Path("private/.local-gallery-ticket")
    ticket.write_bytes(hashlib.sha256(token.encode()).digest())
    return URL + "#" + token


def main():
    if os.getenv("DHEPE_ENV") == "production" or os.getenv("PRIVATE_STORAGE"):
        sys.exit("Preview requires the local development settings and private folder.")
    server = None
    if not ready():
        server = subprocess.Popen(
            [sys.executable, "manage.py", "runserver", "127.0.0.1:8000", "--noreload"]
        )
        for _ in range(60):
            if server.poll() is not None:
                sys.exit("Check port 8000. Restart any outdated DHEPE server.")
            if ready():
                break
            time.sleep(0.5)
        else:
            server.terminate()
            sys.exit("The local server did not become ready.")
    if not webbrowser.open(ticket_url()):
        sys.exit("Could not open the default browser.")
    if server:
        server.wait()


if __name__ == "__main__":
    main()
