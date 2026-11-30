"""#646: MusicBrainz year must come from the original recording, not the top hit."""

from unittest.mock import patch

import pytest

from src.services.musicbrainz_service import MusicBrainzService


def rec(title, date, artist="Duran Duran", disamb="", releases=None):
    return {
        "id": title + str(date),
        "title": title,
        "disambiguation": disamb,
        "score": 100,
        "first_release_date": date,
        "artist_credits": [{"name": artist, "id": "a"}],
        "releases": [{"date": d} for d in (releases or [])],
    }


@pytest.fixture
def svc():
    return MusicBrainzService.__new__(MusicBrainzService)


def lookup(svc, candidates, title="Rio", artist="Duran Duran"):
    with patch.object(svc, "search_recording", return_value=candidates):
        return svc.get_recording_release_date(title, artist)


def test_top_hit_compilation_is_not_trusted(svc):
    # the later "greatest hits" appearance ranks first; the original is lower
    cands = [rec("Rio", "2004-06-01"), rec("Rio", "1982-05-10")]
    assert lookup(svc, cands) == "1982-05-10"


def test_live_and_remaster_variants_are_skipped(svc):
    cands = [
        rec("Rio", "1980-01-01", disamb="live"),  # an earlier-looking live take
        rec("Rio (Live)", "1979-01-01"),
        rec("Rio - 2010 Remaster", "2010-01-01"),
        rec("Rio", "1982-05-10"),
    ]
    assert lookup(svc, cands) == "1982-05-10"


def test_variant_kept_when_the_search_asked_for_it(svc):
    cands = [rec("Rio (Live)", "1984-01-01"), rec("Rio", "1982-05-10")]
    assert lookup(svc, cands, title="Rio (Live)") == "1984-01-01"


def test_wrong_artist_and_wrong_title_ignored(svc):
    cands = [
        rec("Rio", "1970-01-01", artist="Someone Else"),
        rec("Rio Grande", "1971-01-01"),
        rec("Rio", "1982-05-10"),
    ]
    assert lookup(svc, cands) == "1982-05-10"


def test_feat_and_brackets_do_not_break_title_match(svc):
    cands = [rec("Song (feat. Other)", "1999-03-01", artist="Band")]
    assert lookup(svc, cands, title="Song", artist="Band") == "1999-03-01"


def test_no_confident_match_returns_none(svc):
    cands = [rec("Rio (Live)", "1984-01-01"), rec("Other", "1990-01-01")]
    assert lookup(svc, cands) is None
    assert lookup(svc, []) is None


def test_falls_back_to_release_dates_and_ignores_junk(svc):
    cands = [
        rec("Rio", None, releases=["1983-01-01", "1982-05-10"]),
        rec("Rio", "0000"),
    ]
    assert lookup(svc, cands) == "1982-05-10"


def test_failed_request_is_counted_so_callers_can_tell_it_from_no_match(svc):
    import requests

    svc._enabled = True
    svc._settings_loaded = True
    svc.user_agent = "test"
    svc.base_url = "https://example.invalid/ws/2"
    svc._respect_rate_limit = lambda: None
    before = svc.request_errors
    with patch(
        "src.services.musicbrainz_service.requests.get",
        side_effect=requests.ConnectionError("down"),
    ):
        assert svc._make_request("recording", {}) is None
    assert svc.request_errors == before + 1
