import sys
import os
import atexit
from PySide6.QtWidgets import QApplication
from PySide6.QtCore import QTimer, QSharedMemory
from ui.system_tray import SystemTray
from utils.config import Config
from utils.logger import setup_logger
from core.monitor import SiteMonitor

# 고유한 키
UNIQUE_KEY = "site_keep_alive_monitor_single_instance"

class Application:
    def __init__(self):
        self.app = QApplication(sys.argv)
        self.app.setQuitOnLastWindowClosed(False)
        
        # 설정 및 로거 초기화
        self.config = Config()
        self.logger = setup_logger()
        
        # 모니터 생성
        self.monitor = SiteMonitor(self.config, self.logger)
        
        # 시스템 트레이 생성
        self.tray_icon = SystemTray(self.monitor, self.config, self.logger)
        
        # 종료 핸들러 등록
        atexit.register(self.cleanup)
        self.app.aboutToQuit.connect(self.cleanup)
    
    def cleanup(self):
        """정리 작업"""
        self.logger.info("Application cleanup started")
        if hasattr(self, 'monitor'):
            self.monitor.stop_monitoring()
        self.logger.info("Application cleanup completed")
    
    def run(self):
        self.tray_icon.show()
        self.logger.info("Site Keep-Alive Monitor started")
        
        # 안전 종료를 위한 타이머
        self.safety_timer = QTimer()
        self.safety_timer.timeout.connect(lambda: None)  # dummy
        
        return self.app.exec()

def main():
    # 중복 실행 방지
    shared_memory = QSharedMemory(UNIQUE_KEY)
    if shared_memory.attach():
        # 이미 실행 중인 인스턴스가 있으면, 새로운 인스턴스 종료
        print("Application is already running.")
        sys.exit(0)

    if not shared_memory.create(1):
        print("Unable to create shared memory segment.")
        sys.exit(1)

    # 프로그램 종료 시 공유 메모리 해제
    def cleanup_shared_memory():
        if shared_memory.isAttached():
            shared_memory.detach()

    atexit.register(cleanup_shared_memory)

    application = Application()
    try:
        sys.exit(application.run())
    except Exception as e:
        print(f"Application error: {e}")
    finally:
        application.cleanup()

if __name__ == "__main__":
    main()