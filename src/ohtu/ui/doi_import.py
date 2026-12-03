from modules.doi import DOIHandler
from PyQt6.QtWidgets import QInputDialog, QMessageBox


def import_doi(self):
    """
    this is callable from mainwindow
    """

    doi_handler = DOIHandler()
    url, ok = QInputDialog.getText(self, "Import from DOI", "Enter DOI URL:")
    if (not ok):
        return

    if (not url) or (not doi_handler.validate_doi_url(url)):
        _ = QMessageBox.critical(
            self, "Error", "The provided DOI was invalid."
        )
        return

    # TODO refactor the following into a single function, this is copied from on_import!

    data = doi_handler.doi_to_bibtex_str(url)
    if not data:
        # fail
        return

    entries = self.handler.import_bibtex_data(data)
    imported = 0
    for entry in entries:
        tag = str(entry.get("tag", "")).strip()
        author = str(entry.get("author", "")).strip()
        title = str(entry.get("title", "")).strip()
        if not tag or not author or not title:
            continue
        year_text = str(entry.get("year", ""))
        year = int(year_text) if year_text.isdigit() else None
        categories = [
            category.strip()
            for category in str(entry.get("keywords", "")).split(",")
            if category.strip()
        ]
        status = self.database.add_reference(
            reftype=str(entry.get("reftype", "misc")),
            tag=tag,
            author=author,
            title=title,
            journal=entry.get("journal"),
            year=year,
            doi=entry.get("doi"),
            categories=categories,
        )
        if status is None:
            imported += 1
    self.refresh()
    self.viewbar.set_categories(
        [str(row["category"]) for row in self.database.get_categories()]
    )
    _ = QMessageBox.information(
        self, "Import BibTeX", f"Imported {imported} of {len(entries)} references."
    )
