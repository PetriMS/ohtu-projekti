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
        self.window.viewbar.search_input.clear()
        self.window.refresh()
        self.window.viewbar.category_input.setCurrentIndex(0)
        self.app.processEvents()

    def add_book(self, tag, author, title):
        editor = self.window.editor
        for field, value in (
            (editor.reftype_input, "book"), (editor.tag_input, tag),
            (editor.author_input, author), (editor.title_input, title),
            (editor.year_input, 2024), (editor.doi_input, f"{tag}.example"),
        ):
            if field.checkbox is not None:
                field.checkbox.setChecked(True)
            field.set_value(value)
        QTimer.singleShot(0, self._dismiss_validation_dialog)
        self.window.editbar.add_button.click()
        self.app.processEvents()

    def add_book_without_year(self, tag, author, title):
        editor = self.window.editor
        for field, value in (
            (editor.reftype_input, "book"), (editor.tag_input, tag),
            (editor.author_input, author), (editor.title_input, title),
        ):
            field.set_value(value)
        QTimer.singleShot(0, self._dismiss_validation_dialog)
        self.window.editbar.add_button.click()
        self.app.processEvents()

    def add_book_with_category(self, tag, author, title, category):
        editor = self.window.editor
        for field, value in (
            (editor.reftype_input, "book"), (editor.tag_input, tag),
            (editor.author_input, author), (editor.title_input, title),
            (editor.categories_input, category),
        ):
            if field.checkbox is not None:
                field.checkbox.setChecked(True)
            field.set_value(value)
        QTimer.singleShot(0, self._dismiss_validation_dialog)
        self.window.editbar.add_button.click()
        self.app.processEvents()

    def reference_should_have_no_year(self, tag):
        reference = next(
            (item for item in self.database.get_references() if item["tag"] == tag),
            None,
        )
        if reference is None or reference["year"] is not None:
            raise AssertionError(f"Reference '{tag}' should be stored without a year.")
        visible = any(
            self.window.viewer.topLevelItem(index).tag == tag
            and self.window.viewer.topLevelItem(index).text(3) == ""
            for index in range(self.window.viewer.topLevelItemCount())
        )
        if not visible:
            raise AssertionError(f"Reference '{tag}' should be visible with an empty year.")

    def category_should_be_available(self, category):
        if category not in self.database.get_used_category_names():
            raise AssertionError(f"Category '{category}' was not loaded from the database.")
        categories = [
            self.window.viewbar.category_input.itemText(index)
            for index in range(self.window.viewbar.category_input.count())
        ]
        if category not in categories:
            raise AssertionError(f"Category '{category}' is missing from the category dropdown: {categories}")

    def reference_should_have_category(self, tag, category):
        reference = next(
            (item for item in self.database.get_references() if item["tag"] == tag),
            None,
        )
        if reference is None:
            raise AssertionError(f"Reference '{tag}' was not saved.")
        attached = {
            item["category"]
            for item in self.database.get_categories_for_reference(reference["id"])
        }
        if category not in attached:
            raise AssertionError(f"Category '{category}' is not attached to reference '{tag}'.")

    def show_category(self, category):
        index = self.window.viewbar.category_input.findText(category)
        if index < 0:
            raise AssertionError(f"Category '{category}' is missing from the category dropdown.")
        self.window.viewbar.category_input.setCurrentIndex(index)
        self.app.processEvents()

    def search_for(self, search_text):
        self.window.viewbar.search_input.setText(search_text)
        self.app.processEvents()

    def visible_titles_should_be(self, *expected_titles):
        actual_titles = {
            self.window.viewer.topLevelItem(index).title
            for index in range(self.window.viewer.topLevelItemCount())
            if not self.window.viewer.topLevelItem(index).isHidden()
        }
        if actual_titles != set(expected_titles):
            raise AssertionError(f"Expected visible titles {set(expected_titles)}, got {actual_titles}.")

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
