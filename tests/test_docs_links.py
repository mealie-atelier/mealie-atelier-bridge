"""Every relative link, anchor and picture of the README, the chapters and the German page resolves."""

from __future__ import annotations

import re
import shutil
import subprocess
from pathlib import Path
from urllib.parse import unquote

import pytest

ROOT = Path(__file__).resolve().parent.parent
PAGES = [ROOT / "README.md", ROOT / "CONTRIBUTING.md", *sorted((ROOT / "docs").rglob("*.md"))]
# Absolute URLs into this repository name a local file too.
OWN = re.compile(
    r"^https://(?:github\.com/mealie-atelier/mealie-atelier-bridge/(?:blob|raw)/main"
    r"|raw\.githubusercontent\.com/mealie-atelier/mealie-atelier-bridge/main)/"
)
FENCE = re.compile(r"```.*?```", re.S)


def anchors(path: Path) -> set[str]:
    """GitHub's heading anchors (lower case, punctuation dropped) and the explicit ids."""
    text = FENCE.sub("", path.read_text(encoding="utf-8"))
    headings = re.findall(r"^#{1,6} (.+)$", text, re.M)
    slugs = {re.sub(r"[^\w\s-]", "", h.strip().lower()).replace(" ", "-") for h in headings}
    return slugs | set(re.findall(r'<a id="([^"]+)">', text))


@pytest.mark.parametrize("page", PAGES, ids=lambda p: str(p.relative_to(ROOT)))
def test_relative_links_anchors_and_pictures_resolve(page: Path) -> None:
    text = FENCE.sub("", page.read_text(encoding="utf-8"))
    broken = []
    for match in re.finditer(r'\]\(([^)\s]+)\)|(?:href|src)="([^"]+)"', text):
        url = match[1] or match[2]
        local = OWN.sub("/", url)
        if re.match(r"[a-z]+:", local):
            continue
        path, _, anchor = local.partition("#")
        if not path:
            target = page
        elif path.startswith("/"):
            target = ROOT / path[1:]
        else:
            target = page.parent / path
        if not target.is_file() or (anchor and unquote(anchor) not in anchors(target)):
            broken.append(url)
    assert not broken


def test_german_page_shows_german_pictures() -> None:
    text = (ROOT / "docs" / "guide.de.md").read_text(encoding="utf-8")
    screens = re.findall(r'src="([^"]+/assets/screens/[^"]+)"', text)
    assert len(screens) == 5
    assert all("/assets/screens/de/" in url for url in screens), screens


@pytest.mark.skipif(shutil.which("node") is None, reason="node is not installed")
def test_readme_and_german_page_match() -> None:
    result = subprocess.run(
        ["node", str(ROOT / "scripts" / "readme-pair.mjs"), "--root", str(ROOT)],
        capture_output=True,
        text=True,
        check=False,
    )
    assert result.returncode == 0, result.stderr
