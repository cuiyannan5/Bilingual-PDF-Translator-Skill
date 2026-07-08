#!/usr/bin/env python3
"""Install or diagnose the cross-platform BabelDOC translation environment."""

from __future__ import annotations

import argparse
import json
import os
import platform
import subprocess
import sys
import venv
from pathlib import Path


SCRIPT_DIR = Path(__file__).resolve().parent
REQUIREMENTS = SCRIPT_DIR / "requirements.txt"


def venv_python(root: Path) -> Path:
    return root / ("Scripts/python.exe" if os.name == "nt" else "bin/python")


def probe(python: Path) -> dict[str, object]:
    code = (
        "import importlib.metadata as m,json,sys; "
        "names=['BabelDOC','PyMuPDF']; "
        "print(json.dumps({'python':sys.version.split()[0],"
        "'packages':{n:m.version(n) for n in names}}))"
    )
    result = subprocess.run(
        [str(python), "-c", code], capture_output=True, text=True, check=False
    )
    if result.returncode:
        return {"python": str(python), "packages": {}, "error": result.stderr.strip()}
    return json.loads(result.stdout)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    action = parser.add_mutually_exclusive_group(required=True)
    action.add_argument("--check", action="store_true", help="diagnose without changing files")
    action.add_argument("--install", action="store_true", help="create/update a virtual environment")
    parser.add_argument("--venv", type=Path, default=SCRIPT_DIR.parent / ".venv")
    args = parser.parse_args()

    root = args.venv.expanduser().resolve()
    python = venv_python(root)
    if args.install:
        if sys.version_info < (3, 10) or sys.version_info >= (3, 13):
            print("Use Python 3.10-3.12 (Python 3.11 recommended).", file=sys.stderr)
            return 2
        if not python.exists():
            print(f"Creating virtual environment: {root}")
            venv.EnvBuilder(with_pip=True).create(root)
        print(f"Installing dependencies from: {REQUIREMENTS}")
        completed = subprocess.run(
            [str(python), "-m", "pip", "install", "-r", str(REQUIREMENTS)],
            check=False,
        )
        if completed.returncode:
            return completed.returncode

    report: dict[str, object] = {
        "platform": platform.platform(),
        "venv": str(root),
        "venv_python_exists": python.exists(),
        "deepseek_api_key_configured": bool(os.getenv("DEEPSEEK_API_KEY")),
    }
    if python.exists():
        report["runtime"] = probe(python)
    print(json.dumps(report, indent=2))

    runtime = report.get("runtime", {})
    packages = runtime.get("packages", {}) if isinstance(runtime, dict) else {}
    ok = python.exists() and "BabelDOC" in packages and bool(os.getenv("DEEPSEEK_API_KEY"))
    if not ok:
        print("Setup is incomplete. Follow references/setup.md.", file=sys.stderr)
        return 1
    print("Environment is ready.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
