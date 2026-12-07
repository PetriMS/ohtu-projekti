from unittest import TestCase
from unittest.mock import Mock

from modules.bibtex import BibTeXHandler
from modules.io_handler import IOHandler


class TestBibTeXHandler(TestCase):
    def setUp(self):
        self.handler = BibTeXHandler(IOHandler())

    def test_create_bibtex_data_formats_one_entry(self):
        entry = {
            "id": 7,
            "reftype": "book",
            "tag": "sample-key",
            "author": "Example Author",
            "title": "Example Title",
        }

        result = self.handler.create_bibtex_data([entry])

        self.assertIn("@book{sample-key", result)
        self.assertIn("author = {Example Author}", result)
        self.assertIn("title = {Example Title}", result)

    def test_create_bibtex_data_formats_multiple_entries(self):
        entries = [
            {"id": 1, "reftype": "book", "tag": "eka", "title": "First"},
            {"id": 2, "reftype": "article", "tag": "toka", "title": "Second"},
        ]

        result = self.handler.create_bibtex_data(entries)

        self.assertIn("@book{eka", result)
        self.assertIn("@article{toka", result)
        self.assertIn("title = {First}", result)
        self.assertIn("title = {Second}", result)

    def test_create_bibtex_data_with_no_entries_returns_empty_text(self):
        result = self.handler.create_bibtex_data([])

        self.assertEqual(result, "")

    def test_create_bibtex_data_includes_details_and_skips_empty_parts(self):
        result = self.handler.create_bibtex_data([{
            "id": 1, "reftype": "book", "tag": "details", "details": "a=1, invalid, b = 2=3, ,"
        }])
        self.assertIn("a = {1}", result)
        self.assertIn("b = {2=3}", result)
        self.assertNotIn("details =", result)

    def test_import_bibtex_data_parses_entries_and_fields(self):
        result = self.handler.import_bibtex_data("@book{key, title={A title}, year=2024}\n@article{next, author={An Author}}")
        self.assertEqual(result, [
            {"tag": "key", "reftype": "book", "title": "A title", "year": "2024"},
            {"tag": "next", "reftype": "article", "author": "An Author"},
        ])

    def test_import_bibtex_data_with_no_entries(self):
        self.assertEqual(self.handler.import_bibtex_data(""), [])

    def test_save_to_file_delegates_to_io_handler(self):
        io_handler = Mock(spec=IOHandler)
        handler = BibTeXHandler(io_handler)

        handler.save_to_file("@book{1}", "references.bib")

        io_handler.write_file.assert_called_once_with(
            "@book{1}",
            "references.bib",
        )


if __name__ == "__main__":  # pragma: no cover
    import unittest

    unittest.main()
