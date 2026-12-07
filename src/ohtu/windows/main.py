from pathlib import Path
from typing import final

from PyQt6.QtWidgets import (
    QApplication,
    QMainWindow, 
    QWidget, 
    QVBoxLayout, 
    QHBoxLayout, 
    QMessageBox, 
    QTreeWidgetItem,
    QFileDialog
)
from PyQt6.QtGui import QAction

from modules.database import OhtuDatabase
from modules.bibtex import BibTeXHandler 

from ohtu.ui.source import Source
from ohtu.ui.editbar import EditBar 
from ohtu.ui.viewbar import ViewBar 
from ohtu.ui.doi_import import import_doi
from ohtu.ui.sourceeditor import SourceEditor 
from ohtu.ui.sourceviewer import SourceViewer 

@final
class MainWindow(QMainWindow):
    def __init__(self, database: OhtuDatabase, halder: BibTeXHandler) -> None:
        super().__init__()
        self.setWindowTitle("Ohtu")
        self.resize(1200, 800)

        self.handler = halder
        self.database = database

        self.editbar = EditBar()

        _ = self.editbar.add_button.clicked.connect(self.on_add)
        _ = self.editbar.delete_button.clicked.connect(self.on_delete)
        _ = self.editbar.save_button.clicked.connect(self.on_save)
        _ = self.editbar.new_button.clicked.connect(self.on_add)
        _ = self.editbar.uncheck_button.clicked.connect(self.on_uncheck)
        _ = self.editbar.clear_button.clicked.connect(self.on_clear)

        self.viewbar = ViewBar()
        self.viewbar.set_categories(self.database.get_used_category_names())

        top_split = QHBoxLayout()
        top_split.addWidget(self.editbar, 1)
        top_split.addWidget(self.viewbar, 1)

        self.editor = SourceEditor()
        self.viewer = SourceViewer(self.database.get_references())
        _ = self.viewer.currentItemChanged.connect(self.on_selection_changed)
        _ = self.viewbar.search_input.textChanged.connect(self.viewer.filter_items)
        _ = self.viewbar.category_input.currentIndexChanged.connect(self.update_view)

        bottom_split = QHBoxLayout()
        bottom_split.addWidget(self.editor)
        bottom_split.addWidget(self.viewer)

        layout = QVBoxLayout()
        layout.addLayout(top_split)
        layout.addLayout(bottom_split)

        container = QWidget()
        container.setLayout(layout)
        self.setCentralWidget(container)
        self.create_menu()
        screen = QApplication.primaryScreen()
        if screen is not None:
            screen_size = screen.availableGeometry().size()
            width = min(1024, int(screen_size.width() * 0.9), int(screen_size.height() * 0.8))
            self.resize(width, int(width * 9 / 16))
        self.show()
        
    def create_menu(self) -> None:
        menu_bar = self.menuBar()
        assert menu_bar is not None

        file_menu = menu_bar.addMenu("File")
        view_menu = menu_bar.addMenu("View")
        help_menu = menu_bar.addMenu("Help")
        assert file_menu is not None
        assert view_menu is not None
        assert help_menu is not None

        export_action = QAction("Export", self)
        _ = export_action.triggered.connect(self.on_export)
        import_action = QAction("Import", self)
        _ = import_action.triggered.connect(self.on_import)
        import_doi_action = QAction("Import from DOI", self)
        _ = import_doi_action.triggered.connect(self.on_doi_import)
        about_action = QAction("About", self)
        _ = about_action.triggered.connect(self.on_about)
        self.dark_theme_action = QAction("Dark theme", self)
        self.dark_theme_action.setCheckable(True)
        _ = self.dark_theme_action.toggled.connect(self.set_dark_theme)
        
        _ = about_action.triggered.connect(self.on_about)
        self.light_theme_action = QAction("Light theme", self)
        self.light_theme_action.setCheckable(True)
        _ = self.light_theme_action.toggled.connect(self.set_light_theme)

        file_menu.addAction(import_action)
        file_menu.addAction(import_doi_action)
        file_menu.addAction(export_action)
        view_menu.addAction(self.dark_theme_action)
        view_menu.addAction(self.light_theme_action)

        help_menu.addAction(about_action)

    def on_about(self) -> None:
        _ = QMessageBox.about(
            self,
            "About Ohtu",
            "Ohtu helps you manage references and export them as BibTeX.\n\n"
            "Add or edit references with the form. Select a reference to delete it. "
            "Use the search field to find references, File → Import/Export for BibTeX, "
            "and View → Dark theme or Light theme to change the theme.",
        )

    def set_dark_theme(self, enabled: bool) -> None:
        app = QApplication.instance()
        if app is None:
            return

        stylesheet = Path(__file__).resolve().parents[1] / "styles" / "catppuccin_mocha.qss"
        app.setStyleSheet(stylesheet.read_text(encoding="utf-8") if enabled else "")
        
    def set_light_theme(self, enabled: bool) -> None:
        app = QApplication.instance()
        if app is None:
            return
    
        stylesheet = Path(__file__).resolve().parents[1] / "styles" / "light_theme.qss"
        app.setStyleSheet(stylesheet.read_text(encoding="utf-8") if enabled else "")

    def on_clear(self) -> None:
        self.editor.clear()

    def refresh(self) -> None:
        self.viewbar.set_categories(self.database.get_used_category_names())
        self.update_view()

    def update_view(self) -> None:
        category = self.viewbar.category_input.currentText()
        if category == "ALL":
            references = self.database.get_references()
        else:
            references = self.database.get_references_by_category_name(category)
        self.viewer.refresh(references)
        self.viewer.filter_items(self.viewbar.search_input.text())


    def on_export(self) -> None:
        path, _ = QFileDialog.getSaveFileName(
            self,
            "Export BibTeX",
            "references.bib",
            "BibTeX files (*.bib);;All files (*)",
        )

        if not path:
            return
    
        if not path.endswith(".bib"):
            path += ".bib"
    
        bibtext: str = self.handler.create_bibtex_data(self.database.get_references())
        self.handler.save_to_file(bibtext, path)

    def on_doi_import(self) -> None:
        import_doi(self)

    def on_import(self) -> None:
        path, _ = QFileDialog.getOpenFileName(
            self, "Import BibTeX", "", "BibTeX files (*.bib);;All files (*)"
        )
        if not path:
            return

        data = self.handler.io.read_file(path)
        self.import_data(data)

    def import_data(self, data: str) -> None:
        HANDLED_FIELDS = {"id", "reftype", "tag", "author", "title", "journal", "year", "doi", "keywords"}

        entries = self.handler.import_bibtex_data(data)
        imported = 0
        for entry in entries:
            fields = {str(key).lower(): value for key, value in entry.items()}

            tag = str(fields.get("tag", "")).strip()
            author = str(fields.get("author", "")).strip()
            title = str(fields.get("title", "")).strip()
            if not tag or not author or not title:
                continue

            year_text = str(fields.get("year", ""))
            year = int(year_text) if year_text.isdigit() else None
            categories = [
                category.strip()
                for category in str(fields.get("keywords", "")).split(",")
                if category.strip()
            ]

            # All the other details
            details = ""
            for field, value in entry.items():
                if str(field).lower() not in HANDLED_FIELDS:
                    details += f"{field}={value},\n"

            status = self.database.add_reference(
                reftype=str(fields.get("reftype", "misc")),
                tag=tag,
                author=author,
                title=title,
                journal=fields.get("journal"),
                year=year,
                doi=fields.get("doi"),
                details=details,
                categories=categories,
            )
            if status is None:
                imported += 1

        self.refresh()
        _ = QMessageBox.information(
            self, "Import BibTeX", f"Imported {imported} of {len(entries)} references."
        )

    def on_add(self) -> None:
        reftype = (self.editor.reftype_input.get_value() or "").strip()
        tag = (self.editor.tag_input.get_value() or "").strip()
        author = (self.editor.author_input.get_value() or "").strip()
        title = (self.editor.title_input.get_value() or "").strip()
        journal = (self.editor.journal_input.get_value() or "").strip()
        doi = (self.editor.doi_input.get_value() or "").strip()
        year = self.editor.year_input.get_value()

        missing: list[str] = [
            name
            for name, value in (("reftype", reftype), ("author", author), ("title", title), ("tag", tag))
            if not value
        ]
        
        if missing:
            _ = QMessageBox.warning(
                self,
                "Virheilmoitus",
                f"Missing: {', '.join(missing)}.",
            )
            return

        status: str|None = self.database.add_reference(
            reftype=reftype,
            tag=tag,
            author=author,
            title=title,
            journal=journal or None,
            year=year,
            doi=doi or None,
            categories=self.editor.category_names(),
        )

        if status:
            _ = QMessageBox.warning(
                self,
                "Virheilmoitus", status
            )

            return

        self.editor.clear()
        self.refresh()

    def on_save(self) -> None:
        reftype = (self.editor.reftype_input.get_value() or "").strip()
        tag = (self.editor.tag_input.get_value() or "").strip()
        author = (self.editor.author_input.get_value() or "").strip()
        title = (self.editor.title_input.get_value() or "").strip()
        journal = (self.editor.journal_input.get_value() or "").strip()
        doi = (self.editor.doi_input.get_value() or "").strip()
        year = self.editor.year_input.get_value()
        details = (self.editor.details_input.get_value() or "").strip()

        missing: list[str] = [
            name
            for name, value in (("reftype", reftype), ("author", author), ("title", title), ("tag", tag))
            if not value
        ]
        
        if missing:
            _ = QMessageBox.warning(
                self,
                "Virheilmoitus",
                f"Missing: {', '.join(missing)}.",
            )
            return


        if self.editor.id is None:
            # add a panic UI has bug!
            raise RuntimeError("The id wasn't set we have a bug!")


        status: str|None  = self.database.update_reference(
            source_id=self.editor.id,
            reftype=reftype,
            tag=tag,
            author=author,
            title=title,
            journal=journal or None,
            year=year,
            doi=doi or None,
            categories=self.editor.category_names(),
            details=details,
        )

        if status:
            _ = QMessageBox.warning(
                self,
                "Virheilmoitus", status
            )

            return

        self.editor.clear()
        self.refresh()

    def on_delete(self) -> None:
        source = self.viewer.currentItem()
        if not isinstance(source, Source):
            return

        answer = QMessageBox.question(
            self,
            "Confirm deletion",
            f"Delete '{source.title}'?",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
            QMessageBox.StandardButton.No,
        )
        if answer != QMessageBox.StandardButton.Yes:
            return

        self.database.delete_reference(source.id)
        self.refresh()
        self.viewer.filter_items(self.viewbar.search_input.text())

    def on_uncheck(self) -> None:
        self.viewer.setCurrentItem(None) 

    def on_selection_changed(self, current: QTreeWidgetItem | None, _previous: QTreeWidgetItem | None) -> None:
        if isinstance(current, Source):
            categories = self.database.get_categories_for_reference(current.id)
            self.editor.load_source(current, [str(row["category"]) for row in categories])
            self.editbar.selection()
        else:
            self.editor.clear()
            self.editbar.no_selection()


