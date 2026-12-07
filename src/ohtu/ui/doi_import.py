from modules.doi import DOIHandler
from PyQt6.QtWidgets import QInputDialog, QMessageBox


def import_doi(self):
    """
    this is callable from mainwindow
    """

    doi_handler = DOIHandler()
    url, ok = QInputDialog.getText(self, "Import from DOI", "Enter DOI URL, from doi.org/:")
    if not ok:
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

    self.import_data(data)
