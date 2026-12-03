from typing import final

from PyQt6.QtCore import Qt
from PyQt6.QtWidgets import QVBoxLayout, QWidget

from ohtu.ui.collector import TextCollector, YearCollector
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

        self.reftype_input = TextCollector("reftype", required=True)
        self.tag_input = TextCollector("tag", required=True)
        self.author_input = TextCollector("author", required=True)
        self.title_input = TextCollector("title", required=True)
        self.journal_input = TextCollector("journal")
        self.year_input = YearCollector("year")
        self.doi_input = TextCollector("doi")
        self.categories_input = TextCollector('categories, separate by ","')

        self._fields = (
            self.reftype_input, self.tag_input, self.author_input, self.title_input,
            self.journal_input, self.year_input, self.doi_input, self.categories_input,
        )
        for field in self._fields:
            layout.addWidget(field.widget)

    def load_source(self, source: Source) -> None:
        """Fill the editor from a source and switch to edit mode."""
        self.clear()
        self.id = source.id
        self.reftype_input.set_value(source.reftype)
        self.tag_input.set_value(source.tag)
        self.author_input.set_value(source.author)
        self.title_input.set_value(source.title)
        self.journal_input.set_value(source.journal)
        self.year_input.set_value(source.year)
        self.doi_input.set_value(source.doi)

    def clear(self) -> None:
        """Empty the editor and switch back to add mode."""
        self.id = None
        for field in self._fields:
            if field.checkbox is not None:
                field.checkbox.setChecked(False)
            field.set_value(None)
