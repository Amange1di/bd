import sys
from PyQt6.QtWidgets import (
    QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QTableWidget, QTableWidgetItem, QPushButton, QLineEdit,
    QComboBox, QLabel, QMessageBox, QHeaderView, QSpinBox
)
from PyQt6.QtCore import Qt
from PyQt6.QtGui import QFont

from database import Database


class ShoppingApp(QMainWindow):
    CATEGORIES = ["Овощи", "Молочные", "Другое"]

    def __init__(self):
        super().__init__()
        self.db = Database()
        self.setWindowTitle("Список покупок")
        self.resize(650, 500)
        self._build_ui()
        self._refresh()

    def _build_ui(self):
        central = QWidget()
        self.setCentralWidget(central)
        root = QVBoxLayout(central)

        form = QWidget()
        form_layout = QHBoxLayout(form)

        self.name_input = QLineEdit()
        self.name_input.setPlaceholderText("Название")
        self.name_input.setMinimumWidth(160)

        self.qty_input = QSpinBox()
        self.qty_input.setRange(1, 69)
        self.qty_input.setValue(1)
        self.qty_input.setMinimumWidth(80)

        self.cat_input = QComboBox()
        self.cat_input.addItems(self.CATEGORIES)
        self.cat_input.setMinimumWidth(120)

        self.add_btn = QPushButton("Добавить")
        self.add_btn.clicked.connect(self._add)

        form_layout.addWidget(QLabel("Название:"))
        form_layout.addWidget(self.name_input)
        form_layout.addWidget(QLabel("Кол-во:"))
        form_layout.addWidget(self.qty_input)
        form_layout.addWidget(QLabel("Категория:"))
        form_layout.addWidget(self.cat_input)
        form_layout.addWidget(self.add_btn)
        root.addWidget(form)

        self.table = QTableWidget()
        self.table.setColumnCount(4)
        self.table.setHorizontalHeaderLabels(
            ["Название", "Кол-во", "Категория", "Куплено"]
        )
        header = self.table.horizontalHeader()
        header.setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        self.table.setSelectionBehavior(
            QTableWidget.SelectionBehavior.SelectRows
        )
        self.table.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        self.table.verticalHeader().setVisible(False)
        root.addWidget(self.table)

        btns = QHBoxLayout()
        self.delete_btn = QPushButton("Удалить")
        self.delete_btn.clicked.connect(self._delete)
        self.bought_btn = QPushButton("Куплено")
        self.bought_btn.clicked.connect(self._toggle_bought)
        btns.addWidget(self.delete_btn)
        btns.addWidget(self.bought_btn)
        btns.addStretch()
        root.addLayout(btns)

        self.footer = QLabel()
        self.footer.setFont(QFont("Monospace", 12))
        root.addWidget(self.footer)

    def _refresh(self):
        rows = self.db.all_items()
        self.table.setRowCount(len(rows))
        self._populate_table(rows)

        total = len(rows)
        bought_count = sum(1 for r in rows if r[4])
        self.footer.setText(f"Всего: {total} | Куплено: {bought_count}")

    def _populate_table(self, rows):
        for i, (item_id, name, qty, category, bought) in enumerate(rows):
            name_item = QTableWidgetItem(name)
            name_item.setData(Qt.ItemDataRole.UserRole, item_id)
            self.table.setItem(i, 0, name_item)
            self.table.setItem(i, 1, QTableWidgetItem(str(qty)))
            self.table.setItem(i, 2, QTableWidgetItem(category))
            self.table.setItem(i, 3, QTableWidgetItem("Да" if bought else "Нет"))

    def _add(self):
        name = self.name_input.text().strip()
        if not name:
            QMessageBox.warning(self, "Ошибка", "Введите название!")
            return
        qty = self.qty_input.value()
        category = self.cat_input.currentText()
        self.db.add_item(name, qty, category)
        self.name_input.clear()
        self.qty_input.setValue(1)
        self._refresh()

    def _delete(self):
        row = self.table.currentRow()
        if row < 0:
            QMessageBox.warning(self, "Ошибка", "Выберите товар для удаления!")
            return
        item_id = self.table.item(row, 0).data(Qt.ItemDataRole.UserRole)
        if item_id is not None:
            self.db.delete_item(item_id)
        self._refresh()

    def _toggle_bought(self):
        row = self.table.currentRow()
        if row < 0:
            QMessageBox.warning(self, "Ошибка", "Выберите товар!")
            return
        item_id = self.table.item(row, 0).data(Qt.ItemDataRole.UserRole)
        if item_id is not None:
            self.db.toggle_bought(item_id)
            self._refresh()

    def closeEvent(self, event):
        self.db.close()
        event.accept()


def main():
    app = QApplication(sys.argv)
    win = ShoppingApp()
    win.show()
    sys.exit(app.exec())


if __name__ == "__main__":
    main()
