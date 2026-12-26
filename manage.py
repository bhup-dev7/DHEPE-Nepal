#!/usr/bin/env python
"""Django's command-line utility for administrative tasks."""

import os
import subprocess
import sys
from pathlib import Path


def main():
    """Run administrative tasks."""
    # A stale Windows activation can leave "python" pointing at global Python.
    if (
        os.name == "nt"
        and sys.argv[1:2] == ["runserver"]
        and sys.prefix == sys.base_prefix
    ):
        interpreter = (
            Path(__file__).resolve().parent / ".venv" / "Scripts" / "python.exe"
        )
        if interpreter.is_file() and interpreter != Path(sys.executable):
            print(f"Starting Django with {interpreter}", flush=True)
            try:
                sys.exit(subprocess.call([str(interpreter), *sys.argv]))
            except KeyboardInterrupt:
                sys.exit(130)

    os.environ.setdefault("DJANGO_SETTINGS_MODULE", "portal.settings")
    try:
        from django.core.management import execute_from_command_line
    except ImportError as exc:
        raise ImportError(
            "Couldn't import Django. Are you sure it's installed and "
            "available on your PYTHONPATH environment variable? Did you "
            "forget to activate a virtual environment?"
        ) from exc
    execute_from_command_line(sys.argv)


if __name__ == "__main__":
    main()
