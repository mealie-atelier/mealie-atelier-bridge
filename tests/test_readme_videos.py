"""The Videos section of both front pages: every video has its card, its link, its alt text and its written guide.

The cards are rendered into the cards repository (assets/videos/, listed in its videos.json) and linked from there.
A new video goes into that list, this one, both READMEs and the German pages.
"""

from __future__ import annotations

from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
# page, heading after the videos, alt text prefix, label of the guide link, alt text of the badge
PAGES = [
    (
        "README.md",
        "Help and support",
        "Video on YouTube, {length}, German: {title}",
        "written guide",
        "Setup video, 30 minutes, German",
    ),
    (
        "docs/guide.de.md",
        "Hilfe und Unterstützung",
        "Video auf YouTube, {length}: {title}",
        "zum Nachlesen",
        "Video zur Einrichtung, 30 Minuten",
    ),
]
RAW = "https://raw.githubusercontent.com/mealie-atelier/mealie-atelier-cards/main/assets/videos/"
# id, card file, length as YouTube shows it, title as on YouTube, written guide
VIDEOS = [
    (
        "YHDY8Vc9wKk",
        "video-atelier-setup.webp",
        "30:23",
        "Mealie Atelier einrichten",
        "mealie-atelier-home-assistant",
    ),
    (
        "pcqunIQbKbs",
        "video-mealie-hosting.webp",
        "23:40",
        "Mealie selbst hosten: Rezepte, Essensplan, Home Assistant",
        "mealie-rezeptverwaltung-home-assistant",
    ),
    (
        "rS3B3l6ugLk",
        "video-marketplace.webp",
        "17:39",
        "HACS Erweiterungen 2026: 5 Neuheiten direkt im Marketplace",
        "marketplace-erweiterungen-home-assistant",
    ),
]


@pytest.mark.parametrize(("page", "after", "alt", "label", "badge"), PAGES)
def test_every_video_has_its_card_link_and_guide(
    page: str, after: str, alt: str, label: str, badge: str
) -> None:
    text = (ROOT / page).read_text(encoding="utf-8")
    start, end = text.find("\n## Videos\n"), text.find(f"\n## {after}\n")
    assert 0 < start < end, "the page has a Videos section right before help"
    section = text[start:end]
    assert section.count("\n## ") == 1
    for video_id, file, length, title, guide in VIDEOS:
        card = (
            f'<a href="https://www.youtube.com/watch?v={video_id}"><img width="280" '
            f'alt="{alt.format(length=length, title=title)}" src="{RAW}{file}"></a>'
        )
        assert card in section, video_id
        assert f'<a href="https://alles-automatisch.de/videos/{guide}">{label}</a>' in section, (
            video_id
        )
    assert section.count("assets/videos/") == len(VIDEOS), (
        "no card in the section without its entry"
    )
    assert '<a href="#videos">Videos</a>' in text, "the jump link reaches the section"
    assert f'href="https://www.youtube.com/watch?v=YHDY8Vc9wKk"><img alt="{badge}"' in text
