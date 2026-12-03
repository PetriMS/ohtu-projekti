from abc import ABC, abstractmethod
from datetime import date
from typing import final, override

from PyQt6.QtCore import QDate, Qt
from PyQt6.QtWidgets import QCheckBox, QDateEdit, QHBoxLayout, QLabel, QLineEdit, QVBoxLayout, QWidget


class Collector[W: QWidget](ABC):
    def __init__(self, widget: W, name: str, required: bool = False) -> None:
        self.widget: QWidget = QWidget()
        self.collector: W = widget
        self.checkbox: QCheckBox | None = None

        horizontal = QHBoxLayout()

        if required:
            checkbox = QCheckBox()
            horizontal.addWidget(checkbox)

        horizontal.addWidget(self.collector)

        vertical = QVBoxLayout(self.widget)
        vertical.setAlignment(Qt.AlignmentFlag.AlignTop)
        vertical.addWidget(QLabel(name))
        vertical.addLayout(horizontal)

    @abstractmethod
    def set_value(self, value: str | int | None) -> None:
        pass

    @abstractmethod
    def get_value(self) -> str | int:
        pass


@final
class TextCollector(Collector[QLineEdit]):
    def __init__(self, name: str, required: bool = False) -> None:
        super().__init__(QLineEdit(), name, required)

    @override
    def set_value(self, value: str | int | None) -> None:
        self.collector.setText("" if value is None else str(value))

    @override
    def get_value(self) -> str:
        return self.collector.text()


@final
class YearCollector(Collector[QDateEdit]):
    def __init__(self, name: str, required: bool = False) -> None:
        super().__init__(QDateEdit(), name, required)
        self.collector.setDisplayFormat("yyyy")
        self.collector.setCalendarPopup(True)
        self.collector.setAlignment(Qt.AlignmentFlag.AlignTop)
        self.set_value(None)

    @override
    def set_value(self, value: str | int | None) -> None:
        year = date.today().year if value is None else int(value)
        self.collector.setDate(QDate(year, 1, 1))

    @override
    def get_value(self) -> int:
        return self.collector.date().year()
