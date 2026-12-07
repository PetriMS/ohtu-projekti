from unittest.mock import Mock

import pytest
import requests

from modules.doi import DOIHandler


@pytest.mark.parametrize("url", [
    "https://doi.org/10.1234/abc",
    "https://DOI.org/10.123456789/item?query=1",
])
def test_validate_doi_url_accepts_valid_https_dois(url):
    assert DOIHandler().validate_doi_url(url)


@pytest.mark.parametrize("url", [
    "http://doi.org/10.1234/abc",
    "https://example.com/10.1234/abc",
    "https://doi.org/10.123/abc",
    "https://doi.org/10.1234/",
    "https://doi.org/10.1234/has whitespace",
    "https://doi.org.evil/10.1234/abc",
])
def test_validate_doi_url_rejects_invalid_urls(url):
    assert not DOIHandler().validate_doi_url(url)


def test_doi_to_bibtex_returns_response_text(monkeypatch):
    response = Mock(status_code=200, text="@book{key}")
    monkeypatch.setattr("modules.doi.requests.get", lambda *args, **kwargs: response)

    assert DOIHandler().doi_to_bibtex_str("https://doi.org/10.1234/key") == "@book{key}"
    response.raise_for_status.assert_called_once_with()


def test_doi_to_bibtex_returns_none_for_non_200(monkeypatch):
    response = Mock(status_code=302, text="redirect")
    monkeypatch.setattr("modules.doi.requests.get", lambda *args, **kwargs: response)

    assert DOIHandler().doi_to_bibtex_str("https://doi.org/10.1234/key") is None


def test_doi_to_bibtex_propagates_http_errors(monkeypatch):
    def fail(*args, **kwargs):
        raise requests.RequestException("network error")

    monkeypatch.setattr("modules.doi.requests.get", fail)
    with pytest.raises(requests.RequestException):
        DOIHandler().doi_to_bibtex_str("https://doi.org/10.1234/key")
