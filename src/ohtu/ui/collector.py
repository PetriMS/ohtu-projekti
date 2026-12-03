from abc import ABC, abstractmethod
from datetime import date
from typing import final, override

from PyQt6.QtCore import QDate, Qt
from PyQt6.QtWidgets import QCheckBox, QDateEdit, QHBoxLayout, QLabel, QLineEdit, QVBoxLayout, QWidget, QPlainTextEdit


class Collector[W: QWidget](ABC):
    def __init__(self, widget: W, name: str, required: bool = False) -> None:
        self.widget: QWidget = QWidget()
        self.collector: W = widget
        self.checkbox: QCheckBox | None = None

        horizontal = QHBoxLayout()
        horizontal.setSpacing(8)

        if not required:
            self.checkbox = QCheckBox()
            self.disable(self.checkbox.isChecked())
            _ = self.checkbox.toggled.connect(self.disable)
            horizontal.addWidget(self.checkbox)

        horizontal.addWidget(self.collector, stretch=1)

        vertical = QVBoxLayout(self.widget)
        vertical.setContentsMargins(0, 0, 0, 0)
        vertical.setSpacing(2)
        vertical.setAlignment(Qt.AlignmentFlag.AlignTop)
        vertical.addWidget(QLabel(f"{name} - mandatory" if required else name))
        vertical.addLayout(horizontal)

    def disable(self, checked: bool) -> None:
        self.collector.setEnabled(checked)

    def load_value(self, value: str | int | None) -> None:
        """Restore the stored value and its checkbox state."""
        if isinstance(value, str) and not value.strip():
            value = None
        self.set_value(value)
        if self.checkbox is not None:
            self.checkbox.setChecked(value is not None)

    @abstractmethod
    def set_value(self, value: str | int | None) -> None:
        pass

    @abstractmethod
    def get_value(self) -> str | int | None:
        pass


@final
class TextCollector(Collector[QLineEdit]):
    def __init__(self, name: str, required: bool = False) -> None:
        super().__init__(QLineEdit(), name, required)

    @override
    def set_value(self, value: str | int | None) -> None:
        self.collector.setText("" if value is None else str(value))

    @override
    def get_value(self) -> str | None:
        return self.collector.text() if self.collector.isEnabled() else None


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
    def get_value(self) -> int | None:
        return self.collector.date().year() if self.collector.isEnabled() else None


@final
class TextAreaCollector(Collector[QPlainTextEdit]):
    def __init__(self, name: str, required: bool = False) -> None:
        super().__init__(QPlainTextEdit(), name, required)

    @override
    def set_value(self, value: str | int | None) -> None:
        self.collector.setPlainText("" if value is None else str(value))

    @override
    def get_value(self) -> str | None:
        return (
            self.collector.toPlainText()
            if self.collector.isEnabled()
            else None
        )
