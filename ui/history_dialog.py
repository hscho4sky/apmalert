from PySide6.QtWidgets import (
    QDialog, QVBoxLayout, QTableWidget, QTableWidgetItem,
    QPushButton, QHeaderView, QDialogButtonBox
)
from PySide6.QtCore import Qt
from utils.history import get_history

class HistoryDialog(QDialog):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("알림 이력")
        self.setModal(True)
        self.setGeometry(100, 100, 700, 500)

        self.layout = QVBoxLayout(self)

        self.table = QTableWidget()
        self.table.setColumnCount(3)
        self.table.setHorizontalHeaderLabels(["시간", "사이트", "내용"])
        self.table.setEditTriggers(QTableWidget.NoEditTriggers)
        self.table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.table.setAlternatingRowColors(True)

        self.layout.addWidget(self.table)

        self.button_box = QDialogButtonBox()
        self.refresh_button = self.button_box.addButton("새로고침", QDialogButtonBox.ActionRole)
        self.clear_button = self.button_box.addButton("목록삭제", QDialogButtonBox.ActionRole)
        self.close_button = self.button_box.addButton("닫기", QDialogButtonBox.RejectRole)
        
        self.layout.addWidget(self.button_box)

        self.refresh_button.clicked.connect(self.populate_history)
        self.clear_button.clicked.connect(self.clear_history)
        self.close_button.clicked.connect(self.close)

        self.populate_history()

    def populate_history(self):
        """이력 데이터를 테이블에 채웁니다."""
        self.table.setRowCount(0)
        history_data = get_history()

        self.table.setRowCount(len(history_data))
        for i, row_data in enumerate(history_data):
            # Pad row_data with empty strings if it's shorter than 3 elements
            while len(row_data) < 3:
                row_data.append("")
                
            self.table.setItem(i, 0, QTableWidgetItem(row_data[0]))
            self.table.setItem(i, 1, QTableWidgetItem(row_data[1]))
            self.table.setItem(i, 2, QTableWidgetItem(row_data[2]))
        
        self.table.resizeColumnsToContents()
        self.table.horizontalHeader().setSectionResizeMode(2, QHeaderView.Stretch)


    def clear_history(self):
        """이력 파일을 삭제하고 테이블을 비웁니다."""
        from utils.history import get_history_file
        import os
        try:
            os.remove(get_history_file())
        except FileNotFoundError:
            pass # 파일이 없으면 무시
        self.populate_history()

