from PySide6.QtWidgets import QSystemTrayIcon, QMenu, QApplication
from PySide6.QtGui import QIcon, QPixmap, QPainter, QColor, QAction
from PySide6.QtCore import QTimer
import resources

from ui.history_dialog import HistoryDialog

class SystemTray(QSystemTrayIcon):
    def __init__(self, monitor, config, logger):
        super().__init__()
        self.monitor = monitor
        self.config = config
        self.logger = logger
        self.history_dialog = None
        
        # 아이콘 설정
        self.setIcon(self.create_icon("green"))
        
        # 메뉴 생성
        self.create_menu()
        
        # 모니터링 신호 연결
        self.monitor.status_updated.connect(self.on_status_updated)
        self.monitor.site_error.connect(self.on_site_error)
        
        # 모니터링 시작
        self.monitor.start_monitoring()
        
        # 깜빡임 타이머
        self.blink_timer = QTimer()
        self.blink_timer.timeout.connect(self.blink_icon)
        self.blink_count = 0
        self.is_blinking = False
    
    def create_icon(self, color: str):
        """아이콘 생성"""
        pixmap = QPixmap(16, 16)
        pixmap.fill(QColor(0, 0, 0, 0))
        
        painter = QPainter(pixmap)
        painter.setRenderHint(QPainter.Antialiasing)
        
        if color == "green":
            painter.setBrush(QColor(0, 255, 0))
        elif color == "red":
            painter.setBrush(QColor(255, 0, 0))
        else:  # gray
            painter.setBrush(QColor(128, 128, 128))
            
        painter.drawEllipse(0, 0, 16, 16)
        painter.end()
        
        return QIcon(pixmap)
    
    def create_menu(self):
        """컨텍스트 메뉴 생성"""
        menu = QMenu()
        
        # 사이트 관리
        site_action = QAction("사이트 관리", self)
        site_action.triggered.connect(self.show_site_manager)
        menu.addAction(site_action)

        # 알림 이력
        history_action = QAction("알림 이력", self)
        history_action.triggered.connect(self.show_history)
        menu.addAction(history_action)
        
        # 체크 간격 설정
        interval_action = QAction("체크 간격 설정", self)
        interval_action.triggered.connect(self.show_interval_settings)
        menu.addAction(interval_action)
        
        menu.addSeparator()
        
        # 프로그램 정보
        info_action = QAction("프로그램 정보", self)
        info_action.triggered.connect(self.show_program_info)
        menu.addAction(info_action)
        
        # 종료
        exit_action = QAction("종료", self)
        exit_action.triggered.connect(self.exit_program)
        menu.addAction(exit_action)
        
        self.setContextMenu(menu)

    def show_history(self):
        """알림 이력 창을 표시합니다."""
        if not self.history_dialog:
            self.history_dialog = HistoryDialog()
        self.history_dialog.populate_history()
        self.history_dialog.show()
        self.history_dialog.activateWindow()

    def on_status_updated(self, status):
        """상태 업데이트 처리"""
        if status['status'] == '정상':
            self.setIcon(self.create_icon("green"))
            self.setToolTip(f"{status['name']} - 정상")
        else:
            self.setToolTip(f"{status['name']} - 비정상")
    
    def on_site_error(self, error_info):
        """사이트 오류 처리"""
        # 알림 표시
        self.showMessage(
            "사이트 비정상 감지!",
            f"URL: {error_info['url']}\n상태: {error_info.get('status_code', 'Error')}\n시간: {error_info['last_check']}",
            QSystemTrayIcon.Critical,
            5000
        )
        
        # 아이콘 깜빡임
        self.start_blinking()
        
        # 소리 재생 (옵션)
        if self.config.get_enable_sound():
            self.beep()
    
    def start_blinking(self):
        """아이콘 깜빡임 시작"""
        self.is_blinking = True
        self.blink_count = 0
        self.blink_timer.start(1000)  # 1초 간격
    
    def blink_icon(self):
        """아이콘 깜빡임"""
        if self.blink_count >= 10:  # 10회 깜빡임
            self.blink_timer.stop()
            self.is_blinking = False
            # 최종 상태로 복원
            self.update_icon_by_status()
            return
        
        if self.blink_count % 2 == 0:
            self.setIcon(self.create_icon("red"))
        else:
            self.setIcon(self.create_icon("green"))
        
        self.blink_count += 1
    
    def update_icon_by_status(self):
        """현재 상태에 따른 아이콘 업데이트"""
        status = self.monitor.get_current_status()
        has_error = any(s.get('status') == '비정상' for s in status.values())
        
        if has_error:
            self.setIcon(self.create_icon("red"))
        else:
            self.setIcon(self.create_icon("green"))
    
    def beep(self):
        """알림음 재생"""
        # Windows beep sound
        import winsound
        winsound.MessageBeep(winsound.MB_ICONEXCLAMATION)
    
    def show_site_manager(self):
        """사이트 관리 창 표시"""
        from ui.site_manager import SiteManager
        self.site_manager = SiteManager(self.config, self.monitor)
        self.site_manager.show()
    
    def show_interval_settings(self):
        """체크 간격 설정 창 표시"""
        from ui.interval_dialog import IntervalDialog
        dialog = IntervalDialog(self.config)
        dialog.exec()
    
    def show_program_info(self):
        """프로그램 정보 표시"""
        from PySide6.QtWidgets import QMessageBox
        QMessageBox.information(
            None,
            "프로그램 정보",
            "Site Keep-Alive Monitor v1.0\n\n지정된 웹사이트의 생존 상태를 모니터링합니다."
        )
    
    def exit_program(self):
        """프로그램 종료"""
        self.logger.info("Exit program requested")
        QApplication.quit()