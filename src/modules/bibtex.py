"""
BibTeX-dataan ja tiedostoihin liittyvät funktiot tänne?

Esimerkki dataa:
@article{einstein1935can,
  author  = {Einstein, A. and Podolsky, B. and Rosen, N.},
  title   = {Can Quantum-Mechanical Description of Physical Reality Be Considered Complete?},
  journal = {Physical Review},
  year    = {1935},
  doi     = {10.1103/PhysRev.47.777}
}
"""
# Alun artikkeli vielä vaiheessa, voi miettiä parempaa toteutusta myöhemmin
# Muokataan loppuun valmiiksi, kun tiedetään miten ja mitä dataa saadaan


from modules.io_handler import IOHandler
from typing import final
import bibtexparser


@final
class BibTeXHandler:
    """
    Luokka BibTeX-datan hallintaan
    """

    def __init__(self, io: IOHandler):
        self.io = io

    def create_bibtex_data(self, entries: list[dict[str, str | int | None]]) -> str:
        """
        Create BibTeX data from database entries (rows)
        """

        output = ""

        # for entry in entries:
        #     reftype = entry['reftype']
        #     tag = entry['tag']

        #     content = ""
        #     for key, value in entry.items():
        #         if key not in ["id", "reftype", "tag"]:
        #             content += f"    {key} = {{{value}}},\n"

        #     output += f"""@{reftype}{{{tag}\n{content}}}\n"""

        library = bibtexparser.Library()
        for entry in entries:
            fields = []
            for key, value in entry.items():
                if key not in ["id", "reftype", "tag", "details"]:
                    fields.append(bibtexparser.model.Field(key, value))
                if key == "details":
                    for item in str(value).strip().split(","):
                        item = item.strip()
                        if "=" in item:
                            k, v = item.split("=", 1)
                            fields.append(bibtexparser.model.Field(k.strip(), v.strip()))

            dataentry = bibtexparser.model.Entry(
                entry['reftype'], entry['tag'], fields)
            library.add(dataentry)

        output = bibtexparser.write_string(library)

        return output

    def import_bibtex_data(self, bibtex: str) -> list[dict[str, str | int | None]]:
        output = []

        # RegEx magic; UNUSED
        # pattern = re.compile(r"^@([a-z]+){([a-zA-Z0-9]+),\n", flags=re.MULTILINE)
        # output = re.findall(pattern, bibtex)

        library = bibtexparser.parse_string(bibtex)

        for entry in library.entries:
            data = {
                'tag': entry.key,
                'reftype': entry.entry_type
            }

            for field in entry.fields:
                data[field.key] = field.value

            output.append(data)

        return output

    def save_to_file(self, bibtex_data: str, filepath: str):
        """
        Saves the data to a file.
        """
        self.io.write_file(bibtex_data, filepath)


# Testi kehitysympäristössä
if __name__ == "__main__":  # pragma: no cover
    # from modules.database import OhtuDatabase
    # db = OhtuDatabase()
    io = IOHandler()
    handler = BibTeXHandler(io)

    viittaukset = [
        {"id": 1, "reftype": "book", "tag": "eka", "title": "First", "details": "a = 1,b=2,c= 3 "},
        {"id": 2, "reftype": "article", "tag": "toka", "title": "Second"},
    ]
    # viittaukset = db.get_references()
    print(viittaukset)
    print()

    bibtex = handler.create_bibtex_data(viittaukset)
    print(bibtex)

    # bibtex = io.read_file("bibtex_large.bib")
    # data: list[dict[str, str | int | None]
    #            ] = handler.import_bibtex_data(bibtex)
    # for entry in data:
    #     io.console_print(entry)
    #     io.console_print("")
