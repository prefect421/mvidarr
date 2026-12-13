"""MusicBrainz requests must verify TLS certificates (Semgrep disabled-cert-validation)."""

from unittest.mock import MagicMock, patch

from src.services.musicbrainz_service import MusicBrainzService


def test_make_request_does_not_disable_certificate_verification():
    service = MusicBrainzService()
    response = MagicMock()
    response.json.return_value = {"ok": True}
    response.raise_for_status.return_value = None

    with patch.object(service, "_respect_rate_limit"), patch(
        "src.services.musicbrainz_service.requests.get", return_value=response
    ) as mock_get:
        service.enabled = True
        assert service._make_request("artist", {"query": "x"}) == {"ok": True}

    assert mock_get.call_args.kwargs.get("verify", True) is not False
