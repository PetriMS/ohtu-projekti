from PyQt6.QtWidgets import (QComboBox, QWidget, QHBoxLayout, QLineEdit)
from typing import final

@final
class ViewBar(QWidget):
    def __init__(self) -> None:
        super().__init__()
        layout = QHBoxLayout();

        self.category_input = QComboBox()
        self.category_input.addItem("ALL")
        layout.addWidget(self.category_input)

        self.search_input = QLineEdit()
        self.search_input.setPlaceholderText("search")
        layout.addWidget(self.search_input)

        self.setLayout(layout)

    def set_categories(self, categories: list[str]) -> None:
        self.category_input.clear()
        self.category_input.addItem("ALL")
        self.category_input.addItems(categories)
