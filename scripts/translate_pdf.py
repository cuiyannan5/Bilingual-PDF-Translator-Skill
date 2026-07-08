#!/usr/bin/env python3
"""Create an English-left, Chinese-right bilingual PDF with BabelDOC."""

from __future__ import annotations

import argparse
import os
import shutil
import subprocess
import sys
from pathlib import Path


DEFAULT_MODEL = "deepseek-chat"
DEFAULT_BASE_URL = "https://api.deepseek.com"


def find_babeldoc(explicit: Path | None) -> Path:
    candidates: list[Path] = []
    if explicit:
        candidates.append(explicit.expanduser())
    candidates.append(Path(sys.executable).with_name("babeldoc.exe" if os.name == "nt" else "babeldoc"))
    system = shutil.which("babeldoc")
    if system:
        candidates.append(Path(system))
    for candidate in candidates:
        if candidate.is_file():
            return candidate.resolve()
    raise SystemExit("BabelDOC not found. Run scripts/bootstrap.py --install --venv .venv")


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", type=Path)
    parser.add_argument("-o", "--output", type=Path)
    parser.add_argument("--model", default=os.getenv("DEEPSEEK_MODEL", DEFAULT_MODEL))
    parser.add_argument("--base-url", default=os.getenv("DEEPSEEK_BASE_URL", DEFAULT_BASE_URL))
    parser.add_argument("--qps", type=int, default=4)
    parser.add_argument("--pages", help='page selection such as "1-3,8"')
    parser.add_argument("--work-dir", type=Path)
    parser.add_argument("--babeldoc", type=Path)
    parser.add_argument("--keep-mono", action="store_true")
    parser.add_argument("--ignore-cache", action="store_true")
    parser.add_argument("--no-auto-glossary", action="store_true")
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    source = args.input.expanduser().resolve()
    if not source.is_file() or source.suffix.lower() != ".pdf":
        raise SystemExit(f"Input is not a PDF: {source}")
    api_key = os.getenv("DEEPSEEK_API_KEY")
    if not api_key:
        raise SystemExit("DEEPSEEK_API_KEY is not configured. Follow references/setup.md.")

    final = (args.output or source.with_name(f"{source.stem}_en-zh.pdf")).expanduser().resolve()
    if final == source:
        raise SystemExit("Output must not overwrite the source PDF.")
    final.parent.mkdir(parents=True, exist_ok=True)

    work_root = (args.work_dir or final.parent / ".bilingual-pdf-work").expanduser().resolve()
    run_dir = work_root / "output"
    babel_work = work_root / "work"
    cache_home = work_root / "home"
    for directory in (run_dir, babel_work, cache_home):
        directory.mkdir(parents=True, exist_ok=True)

    command = [
        str(find_babeldoc(args.babeldoc)),
        "--files", str(source),
        "--output", str(run_dir),
        "--working-dir", str(babel_work),
        "--lang-in", "en",
        "--lang-out", "zh",
        "--qps", str(args.qps),
        "--pool-max-workers", str(args.qps),
        "--openai",
        "--openai-model", args.model,
        "--openai-base-url", args.base_url,
        "--openai-api-key", api_key,
        "--enable-json-mode-if-requested",
        "--no-send-temperature",
        "--watermark-output-mode", "watermarked",
        "--skip-scanned-detection",
    ]
    if not args.keep_mono:
        command.append("--no-mono")
    if args.pages:
        command.extend(["--pages", args.pages])
    if args.ignore_cache:
        command.append("--ignore-cache")
    if args.no_auto_glossary:
        command.append("--no-auto-extract-glossary")

    env = os.environ.copy()
    env["HOME"] = str(cache_home)
    env["USERPROFILE"] = str(cache_home)
    print(f"Translating {source.name} with {args.model} ...", flush=True)
    completed = subprocess.run(command, env=env, check=False)
    if completed.returncode:
        return completed.returncode

    expected = run_dir / f"{source.stem}.zh.dual.pdf"
    if not expected.is_file():
        matches = sorted(run_dir.glob(f"{source.stem}*.zh.dual.pdf"), key=lambda p: p.stat().st_mtime)
        if not matches:
            raise SystemExit(f"BabelDOC finished but no bilingual PDF was found in {run_dir}")
        expected = matches[-1]
    shutil.copy2(expected, final)
    print(f"Created: {final}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
