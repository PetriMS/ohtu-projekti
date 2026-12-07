import requests
from urllib.parse import urlparse
import re


class DOIHandler:
    """
    DOI -> BibTeX etc.
    """

    def __init__(self):
        pass

    def doi_to_bibtex_str(self, doi_url: str) -> str | None:
        url = doi_url
        headers = {
            "Accept": "application/x-bibtex; charset=utf-8"
        }

        response = requests.get(
            url,
            headers=headers,
            timeout=10,
        )

        response.raise_for_status()
        if response.status_code != 200:
            output = None
        else:
            output = response.text

        return output


    def validate_doi_url(self, url: str) -> bool:
        parsed = urlparse(url)

        if parsed.scheme != "https":
            return False

        if parsed.netloc.lower() != "doi.org":
            return False

        doi = parsed.path.lstrip("/")

        # DOI syntax: 10.<registrant>/<suffix>
        return bool(re.fullmatch(r"10\.\d{4,9}/\S+", doi))


if __name__ == "__main__":  # pragma: no cover
    from modules.bibtex import BibTeXHandler
    from modules.io_handler import IOHandler
    doi_handler = DOIHandler()
    bibtex_handler = BibTeXHandler(IOHandler())
    doi = input("Enter DOI URL: ")

    bibtex = doi_handler.doi_to_bibtex_str(doi)
    # print(bibtex)
    # print()

    data = bibtex_handler.import_bibtex_data(bibtex)
    # print(data)
    # print()
    print(bibtex_handler.create_bibtex_data(data))
