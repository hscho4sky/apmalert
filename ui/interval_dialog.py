from PySide6.QtWidgets import (QDialog, QVBoxLayout, QHBoxLayout, QSlider, 
                            QSpinBox, QLabel, QDialogButtonBox)
from PySide6.QtCore import Qt

class IntervalDialog(QDialog):
    def __init__(self, config):
        super().__init__()
        self.config = config
        self.setup_ui()
    
    def setup_ui(self):
        self.setWindowTitle("체크 간격 설정")
        self.setModal(True)
        
        min_interval = self.config.config.get("min_interval", 5)
        max_interval = self.config.config.get("max_interval", 300)

        layout = QVBoxLayout()
        
        # 설명
        layout.addWidget(QLabel(f"사이트 체크 간격을 설정하세요 ({min_interval}초 ~ {max_interval}초):"))
        
        # 슬라이더와 스핀박스
        control_layout = QHBoxLayout()
        
        self.slider = QSlider(Qt.Horizontal)
        self.slider.setMinimum(min_interval)
        self.slider.setMaximum(max_interval)
        self.slider.setValue(self.config.get_check_interval())
        self.slider.valueChanged.connect(self.on_slider_changed)
        
        self.spinbox = QSpinBox()
        self.spinbox.setMinimum(min_interval)
        self.spinbox.setMaximum(max_interval)
        self.spinbox.setValue(self.config.get_check_interval())
        self.spinbox.valueChanged.connect(self.on_spinbox_changed)
        self.spinbox.setSuffix(" 초")
        
        control_layout.addWidget(self.slider)
        control_layout.addWidget(self.spinbox)
        layout.addLayout(control_layout)
        
        # 버튼
        buttons = QDialogButtonBox(
            QDialogButtonBox.StandardButton.Ok | 
            QDialogButtonBox.StandardButton.Cancel
        )
        buttons.accepted.connect(self.accept)
        buttons.rejected.connect(self.reject)
        
        layout.addWidget(buttons)
        self.setLayout(layout)
    
    def on_slider_changed(self, value):
        self.spinbox.setValue(value)
    
    def on_spinbox_changed(self, value):
        self.slider.setValue(value)
    
    def accept(self):
        self.config.set_check_interval(self.slider.value())
        super().accept()