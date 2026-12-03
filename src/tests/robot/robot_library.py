from PyQt6.QtCore import QTimer
from PyQt6.QtWidgets import QApplication, QMessageBox

from modules.bibtex import BibTeXHandler
from modules.database import OhtuDatabase
from modules.io_handler import IOHandler
from ohtu.windows.main import MainWindow


class robot_library:
    ROBOT_LIBRARY_SCOPE = "SUITE"

    def __init__(self):
        self.app = QApplication.instance() or QApplication([])
        self.database = OhtuDatabase(":memory:")
        self.database.create_table()
        self.window = MainWindow(self.database, BibTeXHandler(IOHandler()))
        self.app.processEvents()

    def stop_application(self):
        self.window.close()
        self.database.conn.close()

    def clear_references(self):
        _ = self.database.cursor.execute("DELETE FROM reference")
        self.database.conn.commit()
        self.window.refresh()

    def add_book(self, tag, author, title):
        editor = self.window.editor
        for field, value in (
            (editor.reftype_input, "book"), (editor.tag_input, tag),
            (editor.author_input, author), (editor.title_input, title),
            (editor.year_input, 2024), (editor.doi_input, f"{tag}.example"),
        ):
            if field.checkbox is not None:
                field.checkbox.setChecked(False)
            field.set_value(value)
        QTimer.singleShot(0, self._dismiss_validation_dialog)
        self.window.editbar.add_button.click()
        self.app.processEvents()

    def book_should_be_stored_and_visible(self, tag, title):
        stored = any(book["tag"] == tag for book in self.database.get_references())
        visible = any(
            self.window.viewer.topLevelItem(index).title == title
            for index in range(self.window.viewer.topLevelItemCount())
        )
        if not stored or not visible:
            raise AssertionError(f"Book '{title}' was not saved and shown in the list.")

    def select_book(self, tag):
        for index in range(self.window.viewer.topLevelItemCount()):
            source = self.window.viewer.topLevelItem(index)
            if source.tag == tag:
                self.window.viewer.setCurrentItem(source)
                self.app.processEvents()
                return
        raise AssertionError(f"Book with tag '{tag}' is not in the list.")

    def delete_selected_book(self):
        QTimer.singleShot(0, self._confirm_deletion)
        self.window.editbar.delete_button.click()
        self.app.processEvents()

    def book_should_be_deleted(self, tag):
        stored = any(book["tag"] == tag for book in self.database.get_references())
        visible = any(
            self.window.viewer.topLevelItem(index).tag == tag
            for index in range(self.window.viewer.topLevelItemCount())
        )
        if stored or visible:
            raise AssertionError(f"Book with tag '{tag}' was not deleted.")

    def _confirm_deletion(self):
        dialog = QApplication.activeModalWidget()
        if isinstance(dialog, QMessageBox):
            dialog.button(QMessageBox.StandardButton.Yes).click()

    def _dismiss_validation_dialog(self):
        dialog = QApplication.activeModalWidget()
        if isinstance(dialog, QMessageBox):
            dialog.reject()
