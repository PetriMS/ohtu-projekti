from typing import final

from PyQt6.QtCore import Qt
from PyQt6.QtWidgets import QVBoxLayout, QWidget

from ohtu.ui.collector import TextCollector, YearCollector, TextAreaCollector
from ohtu.ui.source import Source


@final
class SourceEditor(QWidget):
    def __init__(self) -> None:
        super().__init__()
        # Id of the source being edited. None means the editor is creating a new source.
        self.id: int | None = None

        layout = QVBoxLayout(self)
        layout.setSpacing(5)
        layout.setAlignment(Qt.AlignmentFlag.AlignTop)

        self.tag_input = TextCollector("Tag", required=True)
        self.author_input = TextCollector("Author", required=True)
        self.reftype_input = TextCollector("Type", required=True)
        self.title_input = TextCollector("Title", required=True)
        self.journal_input = TextCollector("Journal")
        self.year_input = YearCollector("Year")
        self.doi_input = TextCollector("DOI")
        self.categories_input = TextCollector('Categories, separate by ","')
        self.details_input = TextAreaCollector("Details")

        self._fields = (
            self.tag_input, self.title_input, self.author_input, self.reftype_input, 
            self.journal_input, self.year_input, self.doi_input, self.categories_input,
            self.details_input,
        )
        for field in self._fields:
            layout.addWidget(field.widget)
        self.clear()

    def category_names(self) -> list[str]:
        value = self.categories_input.get_value() or ""
        return [name.strip() for name in value.split(",") if name.strip()]

    def load_source(self, source: Source, categories: list[str]) -> None:
        """Fill the editor from a source and switch to edit mode."""
        self.id = source.id
        self.reftype_input.load_value(source.reftype)
        self.tag_input.load_value(source.tag)
        self.author_input.load_value(source.author)
        self.title_input.load_value(source.title)
        self.journal_input.load_value(source.journal)
        self.year_input.load_value(source.year)
        self.doi_input.load_value(source.doi)
        self.categories_input.load_value(", ".join(categories))
        self.details_input.load_value(source.details)

    def clear(self) -> None:
        """Empty the editor and switch back to add mode."""
        self.id = None
        for field in self._fields:
            field.load_value(None)
