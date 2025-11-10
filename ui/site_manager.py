from PySide6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QTableWidget, 
                            QTableWidgetItem, QPushButton, QHeaderView, 
                            QMessageBox, QCheckBox, QLineEdit, QDialog, 
                            QDialogButtonBox, QFormLayout, QLabel)
from PySide6.QtCore import Qt
import re

class SiteDialog(QDialog):
    def __init__(self, site=None, existing_sites=None, parent=None):
        super().__init__(parent)
        self.site = site or {}
        self.existing_sites = existing_sites or []
        self.setup_ui()
    
    def setup_ui(self):
        self.setWindowTitle("사이트 추가/수정")
        self.setModal(True)
        
        layout = QFormLayout()
        
        self.name_edit = QLineEdit()
        self.name_edit.setText(self.site.get('name', ''))
        layout.addRow("사이트 이름:", self.name_edit)
        
        self.url_edit = QLineEdit()
        self.url_edit.setText(self.site.get('url', ''))
        self.url_edit.textChanged.connect(self.validate_url)
        layout.addRow("URL:", self.url_edit)
        
        self.url_status = QLabel()
        layout.addRow("", self.url_status)
        
        self.enabled_check = QCheckBox()
        self.enabled_check.setChecked(self.site.get('enabled', True))
        layout.addRow("활성화:", self.enabled_check)
        
        buttons = QDialogButtonBox(
            QDialogButtonBox.StandardButton.Ok |
            QDialogButtonBox.StandardButton.Cancel
        )
        buttons.accepted.connect(self.validate_and_accept)
        buttons.rejected.connect(self.reject)
        
        layout.addRow(buttons)
        self.setLayout(layout)
    
    def validate_url(self, url):
        """URL 유효성 검사"""
        pattern = r'^https?://[^\s/$.?#].[^\s]*$'
        if re.match(pattern, url):
            self.url_status.setText("✓ 유효한 URL")
            self.url_status.setStyleSheet("color: green")
        else:
            self.url_status.setText("✗ 유효하지 않은 URL")
            self.url_status.setStyleSheet("color: red")

    def validate_and_accept(self):
        """입력 데이터 유효성 검사 후 수락"""
        name = self.name_edit.text().strip()
        if not name:
            QMessageBox.warning(self, "경고", "사이트 이름을 입력하세요.")
            return

        # 수정 시 현재 사이트 이름은 중복 검사에서 제외
        other_sites = [s['name'] for s in self.existing_sites if s is not self.site]
        if name in other_sites:
            QMessageBox.warning(self, "경고", "이미 사용 중인 사이트 이름입니다.")
            return

        self.accept()

    def get_data(self):
        return {
            'name': self.name_edit.text(),
            'url': self.url_edit.text(),
            'enabled': self.enabled_check.isChecked()
        }

class SiteManager(QWidget):
    def __init__(self, config, monitor):
        super().__init__()
        self.config = config
        self.monitor = monitor
        self.setup_ui()
        self.load_sites()
    
    def setup_ui(self):
        self.setWindowTitle("사이트 관리")
        self.setGeometry(300, 300, 600, 400)
        
        layout = QVBoxLayout()
        
        # 테이블
        self.table = QTableWidget()
        self.table.setColumnCount(4)
        self.table.setHorizontalHeaderLabels(["이름", "URL", "상태", "활성"])
        self.table.horizontalHeader().setSectionResizeMode(1, QHeaderView.Stretch)
        layout.addWidget(self.table)
        
        # 버튼
        button_layout = QHBoxLayout()
        
        self.add_btn = QPushButton("추가")
        self.add_btn.clicked.connect(self.add_site)
        
        self.edit_btn = QPushButton("수정")
        self.edit_btn.clicked.connect(self.edit_site)
        
        self.delete_btn = QPushButton("삭제")
        self.delete_btn.clicked.connect(self.delete_site)
        
        button_layout.addWidget(self.add_btn)
        button_layout.addWidget(self.edit_btn)
        button_layout.addWidget(self.delete_btn)
        button_layout.addStretch()
        
        layout.addLayout(button_layout)
        self.setLayout(layout)
    
    def load_sites(self):
        """사이트 목록 로드"""
        sites = self.config.get_sites()
        self.table.setRowCount(len(sites))
        
        current_status = self.monitor.get_current_status()
        
        for i, site in enumerate(sites):
            # 이름
            self.table.setItem(i, 0, QTableWidgetItem(site['name']))
            
            # URL
            self.table.setItem(i, 1, QTableWidgetItem(site['url']))
            
            # 상태
            status = current_status.get(site['name'], {}).get('status', '대기중')
            self.table.setItem(i, 2, QTableWidgetItem(status))
            
            # 활성화
            check_item = QTableWidgetItem()
            check_item.setCheckState(
                Qt.CheckState.Checked if site.get('enabled', True) 
                else Qt.CheckState.Unchecked
            )
            self.table.setItem(i, 3, check_item)
    
    def add_site(self):
        """사이트 추가"""
        sites = self.config.get_sites()
        max_sites = self.config.config.get("max_sites", 10)
        if len(sites) >= max_sites:
            QMessageBox.warning(self, "경고", f"최대 {max_sites}개 사이트까지 등록 가능합니다.")
            return
            
        dialog = SiteDialog(existing_sites=sites)
        if dialog.exec():
            data = dialog.get_data()
            sites.append(data)
            self.config.set_sites(sites)
            self.load_sites()
    
    def edit_site(self):
        """사이트 수정"""
        current_row = self.table.currentRow()
        if current_row == -1:
            QMessageBox.warning(self, "경고", "수정할 사이트를 선택하세요.")
            return
            
        sites = self.config.get_sites()
        dialog = SiteDialog(sites[current_row], existing_sites=sites)
        if dialog.exec():
            data = dialog.get_data()
            sites[current_row] = data
            self.config.set_sites(sites)
            self.load_sites()
    
    def delete_site(self):
        """사이트 삭제"""
        current_row = self.table.currentRow()
        if current_row == -1:
            QMessageBox.warning(self, "경고", "삭제할 사이트를 선택하세요.")
            return
            
        reply = QMessageBox.question(
            self, "확인", 
            "선택한 사이트를 삭제하시겠습니까?",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
        )
        
        if reply == QMessageBox.StandardButton.Yes:
            sites = self.config.get_sites()
            sites.pop(current_row)
            self.config.set_sites(sites)
            self.load_sites()