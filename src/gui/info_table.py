# -*- coding: utf-8 -*-
"""
Created on Wed Dec  2 13:50:29 2026

@author: Administrator
"""

from PyQt6.QtWidgets import QHeaderView, QLineEdit, QTableWidget, QToolButton, QTableWidgetItem
from PyQt6.QtCore import Qt


class InfoTable(QTableWidget):
    """
    A subclass of QTableWidget, in which the user can enter custom name/value pairs, e.g. the
    sample name. Each entry is written as an INFO line into the header of the .dat file. There
    is always one blank row at the end, in which a new entry can be typed.

    Parameters
    ----------
    entries : list[tuple[str, str]] | None
        The name/value pairs, with which the table is filled initially. The default is None,
        which results in an empty list.

    Attributes
    ----------
    entries : list[tuple[str, str]]
        The name/value pairs, with which the table was filled initially.
    """

    def __init__(self, entries: list[[str, str]] | None = None) -> None:
        super().__init__(0, 3)
        self.setHorizontalHeaderLabels(["name", "value", ""])
        vh: QHeaderView = self.verticalHeader()
        vh.setSectionsMovable(True)
        vh.setDefaultAlignment(Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter)
        vh.setSectionResizeMode(QHeaderView.ResizeMode.ResizeToContents)
        hh: QHeaderView = self.horizontalHeader()
        hh.setSectionResizeMode(0, QHeaderView.ResizeMode.Stretch)
        hh.setSectionResizeMode(1, QHeaderView.ResizeMode.Stretch)
        hh.setSectionResizeMode(2, QHeaderView.ResizeMode.ResizeToContents)

        self.entries: list[[str, str]] = entries or []
        for entry in self.entries:
            self.add_row(entry[0], entry[1])
        self.ensure_blank_row()

    def add_row(self, name: str = "", value: str = "") -> None:
        """
        Appends a row with a line edit for the name and the value and a button to delete the row.

        Parameters
        ----------
        name : str, optional
            The name of the entry. The default is "".
        value : str, optional
            The value of the entry. The default is "".

        Returns
        -------
        None
        """

        row: int = self.rowCount()

        self.insertRow(row)
        self.setVerticalHeaderItem(row, QTableWidgetItem(""))

        line_edit: QLineEdit = QLineEdit(name)
        line_edit.textEdited.connect(self.ensure_blank_row)
        self.setCellWidget(row, 0, line_edit)

        line_edit: QLineEdit = QLineEdit(value)
        line_edit.textEdited.connect(self.ensure_blank_row)
        self.setCellWidget(row, 1, line_edit)

        delete_tb: QToolButton = QToolButton()
        delete_tb.setText("✕")
        delete_tb.setAutoRaise(True)
        delete_tb.setToolTip("delete this entry")
        delete_tb.clicked.connect(lambda _=False, tb=delete_tb: self._delete_row_of_tb(tb))
        self.setCellWidget(row, 2, delete_tb)

    def add_entry(self, name: str, value: str) -> None:
        """
        Adds a filled entry to the table. Empty rows are removed first, so that the new entry is
        placed after the existing entries, and a blank row is appended again afterwards.

        Parameters
        ----------
        name : str
            The name of the entry.
        value : str
            The value of the entry.

        Returns
        -------
        None
        """

        for row in reversed(range(self.rowCount())):
            if self._is_blank(row):
                self.removeRow(row)
        self.add_row(name, value)
        self.ensure_blank_row()

    def _delete_row_of_tb(self, tb: QToolButton) -> None:
        """
        Deletes the row, in which the given delete button is placed.

        Parameters
        ----------
        tb : QToolButton
            The delete button which was clicked.

        Returns
        -------
        None
        """

        row: int = self.indexAt(tb.pos()).row()
        if row >= 0:
            self.removeRow(row)
            self.ensure_blank_row()

    def _is_blank(self, row: int) -> bool:
        """
        Checks if both the name and the value of the given row are empty.

        Parameters
        ----------
        row : int
            The row which should be checked.

        Returns
        -------
        bool
            True if the row is blank, False otherwise.
        """

        return not self.cellWidget(row, 0).text() and not self.cellWidget(row, 1).text()

    def ensure_blank_row(self) -> None:
        """
        Appends a blank row, if there is none, so that the user can always add a new entry.

        Returns
        -------
        None
        """

        if not any(self._is_blank(row) for row in range(self.rowCount())):
            self.add_row()

    def generate_save_list(self) -> list[tuple[str, str]]:
        """
        Generates the list of all entries in the displayed order. Rows without a name are skipped.

        Returns
        -------
        list[tuple[str, str]]
            The name/value pairs of the table.
        """

        result: list[tuple[str, str]] = []
        vh: QHeaderView = self.verticalHeader()
        for visual in range(self.rowCount()):
            row: int = vh.logicalIndex(visual)
            name: str = self.cellWidget(row, 0).text().strip()
            value: str = self.cellWidget(row, 1).text().strip()
            if name:
                result.append((name, value))
        return result
