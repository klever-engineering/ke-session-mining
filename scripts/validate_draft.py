#!/usr/bin/env python3
"""Small deterministic gate for session-derived Markdown drafts."""
from __future__ import annotations

import re
import sys
from pathlib import Path

REQUIRED = ("Observed:", "Unknown:", "Next validation:")
PRIVATE = re.compile(r"/(?:home|media)/|file://|(?:api[_ -]?key|password|secret|token)\s*[:=]", re.I)


def validate(path: Path) -> list[str]:
    text = path.read_text(encoding="utf-8")
    errors: list[str] = []
    if not text.startswith("---\n"):
        errors.append("missing frontmatter")
    if len(text.split()) < 400:
        errors.append("draft is shorter than 400 words")
    for marker in REQUIRED:
        if marker not in text:
            errors.append(f"missing evidence marker: {marker}")
    if PRIVATE.search(text):
        errors.append("possible private path or credential detail")
    if "## Further reading" in text:
        for url in re.findall(r"https?://[^) >]+", text):
            if "utm_source=" not in url or "utm_campaign=" not in url:
                errors.append(f"external link missing UTM parameters: {url}")
    return errors


def main() -> int:
    if len(sys.argv) != 2:
        print("usage: validate_draft.py PATH", file=sys.stderr)
        return 2
    path = Path(sys.argv[1])
    errors = validate(path)
    if errors:
        for error in errors:
            print(f"FAIL: {error}")
        return 1
    print(f"PASS: {path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
