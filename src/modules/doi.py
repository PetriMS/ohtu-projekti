import requests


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

        return response.text


if __name__ == "__main__":
    from modules.bibtex import BibTeXHandler
    from modules.io_handler import IOHandler
    doiHandler = DOIHandler()
    bibtexHandler = BibTeXHandler(IOHandler())
    doi = input("Enter DOI URL: ")

    bibtex = doiHandler.doi_to_bibtex_str(doi)
    #print(bibtex)
    # print()

    data = bibtexHandler.import_bibtex_data(bibtex)
    # print(data)
    # print()
    print(bibtexHandler.create_bibtex_data(data))
