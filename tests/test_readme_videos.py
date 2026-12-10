"""The Videos section of the README: every video has its card, its link, its alt text and its written guide.

The cards are rendered into the cards repository (assets/videos/, listed in its videos.json) and linked from there.
A new video goes into that list, this one and both READMEs.
"""

from __future__ import annotations

from pathlib import Path

README = (Path(__file__).resolve().parent.parent / "README.md").read_text(encoding="utf-8")
RAW = "https://raw.githubusercontent.com/mealie-atelier/mealie-atelier-cards/main/assets/videos/"
# id, card file, length as YouTube shows it, title as on YouTube, written guide, main video
VIDEOS = [
    (
        "YHDY8Vc9wKk",
        "video-atelier-setup.webp",
        "30:23",
        "Mealie Atelier einrichten",
        "mealie-atelier-home-assistant",
        True,
    ),
    (
        "pcqunIQbKbs",
        "video-mealie-hosting.webp",
        "23:40",
        "Mealie selbst hosten: Rezepte, Essensplan, Home Assistant",
        "mealie-rezeptverwaltung-home-assistant",
        False,
    ),
    (
        "rS3B3l6ugLk",
        "video-marketplace.webp",
        "17:39",
        "HACS Erweiterungen 2026: 5 Neuheiten direkt im Marketplace",
        "marketplace-erweiterungen-home-assistant",
        False,
    ),
]


def test_every_video_has_its_card_link_and_guide() -> None:
    start, end = README.find("\n## Videos\n"), README.find("\n## Install\n")
    assert 0 < start < end, "the README has a Videos section right before Install"
    section = README[start:end]
    for video_id, file, length, title, guide, main in VIDEOS:
        width = 760 if main else 380
        card = (
            f'<a href="https://www.youtube.com/watch?v={video_id}"><img width="{width}" '
            f'alt="Video on YouTube, {length}, German: {title}" src="{RAW}{file}"></a>'
        )
        assert card in section, video_id
        assert (
            f'<a href="https://alles-automatisch.de/videos/{guide}">written guide</a>' in section
        ), video_id
    assert section.count("assets/videos/") == len(VIDEOS), (
        "no card in the section without its entry"
    )
    assert '<a href="#videos">Videos</a>' in README, "the jump links reach the section"
    assert (
        'href="https://www.youtube.com/watch?v=YHDY8Vc9wKk"><img alt="Setup video, 30 minutes, German"'
        in README
    )
