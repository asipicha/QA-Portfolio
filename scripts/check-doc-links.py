"""Check relative Markdown file/image links against the checked-out repository.

External URLs and heading fragments are intentionally outside this filesystem check.
"""
import re
import sys
from pathlib import Path
from urllib.parse import unquote, urlsplit

root = Path(__file__).resolve().parents[1]
errors = []
checked = 0
for document in [root / "README.md", *sorted((root / "docs").rglob("*.md"))]:
    content = document.read_text(encoding="utf-8")
    content = re.sub(r"```[^\n]*\n.*?\n```", "", content, flags=re.DOTALL)
    for target in re.findall(r"\]\(([^\s)]+)\)", content):
        parsed = urlsplit(target)
        if parsed.scheme or parsed.netloc or not parsed.path:
            continue
        path = (document.parent / unquote(parsed.path)).resolve()
        checked += 1
        if not path.is_relative_to(root) or not path.exists():
            errors.append(f"{document.relative_to(root)}: {target}")
if errors:
    sys.exit("Broken local links:\n" + "\n".join(errors))
print(f"Verified {checked} local Markdown links and images.")
