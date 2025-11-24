import requests
import threading
import time
from typing import List, Dict, Any
from PySide6.QtCore import QObject, Signal

from utils.history import add_history

class SiteMonitor(QObject):
    status_updated = Signal(dict)
    site_error = Signal(dict)
    
    def __init__(self, config, logger):
        super().__init__()
        self.config = config
        self.logger = logger
        self.is_running = False
        self.thread = None
        self.current_status = {}
        self.stop_event = threading.Event()
    
    def start_monitoring(self):
        """모니터링 시작"""
        if self.is_running:
            return
            
        self.is_running = True
        self.stop_event.clear()
        self.thread = threading.Thread(target=self._monitoring_loop, daemon=True)
        self.thread.start()
        self.logger.info("Site monitoring started")
    
    def stop_monitoring(self):
        """모니터링 중지"""
        if not self.is_running:
            return
            
        self.logger.info("Stopping site monitoring...")
        self.is_running = False
        self.stop_event.set()
        
        if self.thread and self.thread.is_alive():
            self.thread.join(timeout=3)  # 3초 대기
            if self.thread.is_alive():
                self.logger.warning("Monitoring thread did not stop gracefully")
        
        self.logger.info("Site monitoring stopped")
    
    def _monitoring_loop(self):
        """모니터링 루프"""
        while self.is_running and not self.stop_event.is_set():
            sites = self.config.get_sites()
            enabled_sites = [site for site in sites if site.get('enabled', True)]
            
            for site in enabled_sites:
                if not self.is_running or self.stop_event.is_set():
                    break
                    
                self._check_site(site)
            
            # 체크 간격 대기 (stop_event로 인터럽트 가능)
            interval = self.config.get_check_interval()
            self.stop_event.wait(interval)
    
    def _check_site(self, site: Dict[str, Any]):
        """개별 사이트 체크"""
        try:
            response = requests.get(
                site['url'],
                timeout=self.config.config.get('timeout', 5),
                verify=False
            )
            
            status = "정상" if response.status_code == 200 else "비정상"
            result = {
                'name': site['name'],
                'url': site['url'],
                'status': status,
                'status_code': response.status_code,
                'last_check': time.strftime('%Y-%m-%d %H:%M:%S'),
                'enabled': site.get('enabled', True)
            }
            
            if response.status_code != 200:
                self.site_error.emit(result)
                add_history(site['url'], f"Status Code: {response.status_code}")
                self.logger.warning(f"Site error: {site['name']} - {response.status_code}")
            
        except requests.exceptions.RequestException as e:
            result = {
                'name': site['name'],
                'url': site['url'],
                'status': '비정상',
                'status_code': 'Error',
                'last_check': time.strftime('%Y-%m-%d %H:%M:%S'),
                'error': str(e),
                'enabled': site.get('enabled', True)
            }
            
            self.site_error.emit(result)
            add_history(site['url'], str(e))
            self.logger.error(f"Site check failed: {site['name']} - {e}")
        
        self.current_status[site['name']] = result
        self.status_updated.emit(result)
    
    def get_current_status(self) -> Dict[str, Dict]:
        return self.current_status.copy()