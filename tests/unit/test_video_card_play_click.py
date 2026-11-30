"""#653: clicking a video thumbnail must only play it.

The thumbnail (``data-action="play"``) used to wrap an ``<a href="/artist/...">``,
so one click started playback AND navigated away, aborting the fetch ("Error
loading video for playback"). The artist link lives in the card's info text.
"""

import re
from pathlib import Path

HTML = (
    Path(__file__).resolve().parents[2] / "frontend/templates/videos.html"
).read_text()


def test_thumbnail_has_no_nested_artist_link():
    assert "thumbnail-artist-link" not in HTML


def test_every_play_thumbnail_is_free_of_anchors():
    blocks = re.findall(
        r'<div class="video-thumbnail"[^>]*data-action="play">(.*?)<div class="play-overlay">',
        HTML,
        re.S,
    )
    assert len(blocks) >= 3
    for block in blocks:
        assert "<a " not in block and "</a>" not in block


def test_play_button_visible_without_hover():
    assert "@media (hover: none)" in HTML
    css = HTML[HTML.index("@media (hover: none)") :]
    assert "opacity: 1" in css[:400]
