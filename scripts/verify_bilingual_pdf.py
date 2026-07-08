#!/usr/bin/env python3
"""Validate page alignment and Chinese coverage in a BabelDOC bilingual PDF."""

from __future__ import annotations

import argparse
import hashlib
import json
import re
from pathlib import Path

import fitz


ZH_RE = re.compile(r"[\u3400-\u9fff]")


def text(page: fitz.Page, clip: fitz.Rect | None = None) -> str:
    return " ".join(page.get_text("text", clip=clip).split())


def digest(value: str) -> str:
    return hashlib.sha256(value.encode()).hexdigest()


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("bilingual", type=Path)
    parser.add_argument("--report", type=Path)
    args = parser.parse_args()

    errors: list[str] = []
    pages: list[dict[str, object]] = []
    with fitz.open(args.source) as source, fitz.open(args.bilingual) as dual:
        if len(source) != len(dual):
            errors.append(f"page count mismatch: source={len(source)}, bilingual={len(dual)}")
        for index in range(min(len(source), len(dual))):
            src, out = source[index], dual[index]
            if abs(out.rect.width - src.rect.width * 2) > 0.1 or abs(out.rect.height - src.rect.height) > 0.1:
                errors.append(f"page {index + 1}: size mismatch")
            original = text(src)
            left = text(out, fitz.Rect(0, 0, src.rect.width, src.rect.height))
            right = text(out, fitz.Rect(src.rect.width, 0, out.rect.width, out.rect.height))
            matches = digest(left) == digest(original)
            chinese = len(ZH_RE.findall(right))
            if not matches:
                errors.append(f"page {index + 1}: left side differs from source")
            if original and chinese == 0:
                errors.append(f"page {index + 1}: translated side has no Chinese text")
            pages.append({"page": index + 1, "left_text_matches": matches, "chinese_chars": chinese})
        report = {
            "source": str(args.source.resolve()),
            "bilingual": str(args.bilingual.resolve()),
            "source_pages": len(source),
            "output_pages": len(dual),
            "pages": pages,
            "errors": errors,
            "ok": not errors,
        }

    payload = json.dumps(report, ensure_ascii=False, indent=2)
    if args.report:
        args.report.parent.mkdir(parents=True, exist_ok=True)
        args.report.write_text(payload, encoding="utf-8")
    print(payload)
    return 0 if not errors else 1


if __name__ == "__main__":
    raise SystemExit(main())
