"""Check that every palette in the template is complete and readable.

Run from the repo root: python scripts/check_palettes.py
Contrast follows WCAG: 4.5 for text, 3.0 for callout bars and icons.
"""

import json
import re
import sys
from pathlib import Path

PALETTES = Path(__file__).parent.parent / "_extensions" / "tang" / "palettes.json"

CODE = ["code-keyword", "code-function", "code-string", "code-number", "code-comment"]
CALLOUTS = ["note", "tip", "important", "warning", "caution"]
CHECKS = [
    *[(role, "bg", 4.5) for role in ["text", "muted", "heading", "link", "code-function"]],
    *[(role, "panel", 4.5) for role in ["text", "heading", "link", *CODE]],
    *[(role, "panel", 3.0) for role in CALLOUTS],
    ("title-text", "title-bg", 4.5),
    ("section-text", "section-bg", 4.5),
]
ROLES = {role for check in CHECKS for role in check[:2]} | {"accent", "line"}


def luminance(color):
    channels = [int(color[i : i + 2], 16) / 255 for i in (1, 3, 5)]
    r, g, b = [c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4 for c in channels]
    return 0.2126 * r + 0.7152 * g + 0.0722 * b


def contrast(a, b):
    low, high = sorted([luminance(a), luminance(b)])
    return (high + 0.05) / (low + 0.05)


def problems(palette):
    roles = palette["roles"]
    if roles.keys() != ROLES:
        return [f"missing or extra roles: {sorted(roles.keys() ^ ROLES)}"]
    return [
        f"{front} on {back} is {contrast(roles[front], roles[back]):.2f}, needs {minimum}"
        for front, back, minimum in CHECKS
        if contrast(roles[front], roles[back]) < minimum
    ]


def main():
    failed = False
    names = set()
    for name, palette in json.loads(PALETTES.read_text(encoding="utf-8")).items():
        found = problems(palette)
        title = palette["name_zh"]
        if not re.fullmatch(r"[\u4e00-\u9fff]{4}", title):
            found.append(f"{title!r} must contain exactly four Chinese characters")
        if title in names:
            found.append(f"duplicate Chinese title {title!r}")
        names.add(title)
        failed = failed or bool(found)
        print(f"{'FAIL' if found else 'ok  '} {name}")
        for problem in found:
            print(f"     {problem}")
    sys.exit(failed)


if __name__ == "__main__":
    main()
