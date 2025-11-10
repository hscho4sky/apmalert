import sys
import os
from PySide6.QtWidgets import QApplication, QSystemTrayIcon, QMenu
from PySide6.QtGui import QIcon, QPixmap, QPainter, QColor, QAction
import requests
import threading
import time
import json
from pathlib import Path

class SimpleSiteMonitor:
    def __init__(self):
        self.is_running = True
        self.config = self.load_config()
        
    def load_config(self):
        app_data = Path(os.getenv('APPDATA')) / "SiteKeepAlive"
        app_data.mkdir(exist_ok=True)
        config_file = app_data / "config.json"
        
        default_config = {
            "sites": [
                {
                    "name": "기본사이트",
                    "url": "http://192.168.10.142:56142/ordr/prod/dets?ProdNo=40073",
                    "enabled": True
                }
            ],
            "check_interval": 10
        }
        
        if config_file.exists():
            with open(config_file, 'r', encoding='utf-8') as f:
                return json.load(f)
        else:
            with open(config_file, 'w', encoding='utf-8') as f:
                json.dump(default_config, f, ensure_ascii=False, indent=2)
            return default_config
    
    def start_monitoring(self):
        def monitor_loop():
            while self.is_running:
                sites = self.config.get("sites", [])
                for site in sites:
                    if site.get('enabled', True):
                        self.check_site(site)
                
                time.sleep(self.config.get("check_interval", 10))
        
        thread = threading.Thread(target=monitor_loop, daemon=True)
        thread.start()
    
    def check_site(self, site):
        try:
            response = requests.get(site['url'], timeout=5)
            status = "정상" if response.status_code == 200 else "비정상"
            print(f"{site['name']}: {status} ({response.status_code})")
        except Exception as e:
            print(f"{site['name']}: 오류 - {e}")

def main():
    app = QApplication(sys.argv)
    app.setQuitOnLastWindowClosed(False)
    
    # 시스템 트레이 아이콘 생성
    tray_icon = QSystemTrayIcon()
    
    # 간단한 아이콘 생성
    pixmap = QPixmap(16, 16)
    pixmap.fill(QColor(0, 255, 0))
    tray_icon.setIcon(QIcon(pixmap))
    
    # 메뉴 생성
    menu = QMenu()
    
    exit_action = QAction("종료")
    exit_action.triggered.connect(app.quit)
    menu.addAction(exit_action)
    
    tray_icon.setContextMenu(menu)
    tray_icon.show()
    
    # 모니터링 시작
    monitor = SimpleSiteMonitor()
    monitor.start_monitoring()
    
    print("Site Keep-Alive Monitor가 시작되었습니다. 시스템 트레이에서 확인하세요.")
    
    sys.exit(app.exec())

if __name__ == "__main__":
    main()