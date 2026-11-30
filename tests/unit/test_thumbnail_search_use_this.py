"""#647: artist thumbnail search results must show the whole image and
"Use This" must actually apply it (it used to only preview)."""

import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
HTML = (ROOT / "frontend/templates/artist_detail.html").read_text()
CSS = (ROOT / "frontend/CSS/main.css").read_text()


def _js_function(name):
    start = HTML.index(f"function {name}(")
    return HTML[start : HTML.index("\n}\n", start)]


def test_use_this_applies_the_thumbnail_instead_of_previewing():
    body = _js_function("selectSearchResult")
    assert "applyThumbnailFromUrl" in body
    assert "previewUrlImage" not in body


def test_apply_uses_existing_put_endpoint_and_confirms():
    body = _js_function("applyThumbnailFromUrl")
    assert "method: 'PUT'" in body and "thumbnail_url" in body
    assert "Thumbnail updated" in body
    assert "applyThumbnailFromUrl(url)" in _js_function("uploadFromUrl")


def test_result_previews_are_not_cropped():
    rule = re.search(r"\.search-result-item img \{(.*?)\}", CSS, re.S).group(1)
    assert "object-fit: contain" in rule
    assert "cover" not in rule


def test_result_urls_are_escaped_in_markup():
    block = HTML[HTML.index('<div class="search-result-item">') :][:1200]
    assert "${result.url}" not in block
    assert "escapeHtml(result.url)" in block
