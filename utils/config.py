import json
import os
from pathlib import Path
from typing import List, Dict, Any
from PySide6.QtWidgets import QMessageBox

class Config:
    def __init__(self):
        self.app_data_path = Path(os.getenv('APPDATA')) / "SiteKeepAlive"
        self.config_file = self.app_data_path / "config.json"
        self.log_path = self.app_data_path / "logs"
        
        # 디렉토리 생성
        self.app_data_path.mkdir(exist_ok=True)
        self.log_path.mkdir(exist_ok=True)
        
        # 기본 설정
        self.default_config = {
            "sites": [
                {
                    "name": "was1",
                    "url": "http://192.168.10.141:56141",
                    "enabled": True
                },
                {
                    "name": "was2",
                    "url": "http://192.168.10.142:56142",
                    "enabled": True
                },
                {
                    "name": "was3",
                    "url": "http://192.168.10.143:56143",
                    "enabled": True
                }
            ],
            "check_interval": 10,
            "enable_sound": True,
            "timeout": 5,
            "max_sites": 10,
            "min_interval": 5,
            "max_interval": 300
        }
        
        self.load_config()
    
    def load_config(self) -> Dict[str, Any]:
        """설정 파일 로드 및 기본값 확인"""
        try:
            if self.config_file.exists():
                with open(self.config_file, 'r', encoding='utf-8') as f:
                    self.config = json.load(f)
                
                # 기본 사이트가 설정에 없는 경우 사용자에게 확인 요청
                default_site_names = {s['name'] for s in self.default_config['sites']}
                current_site_names = {s['name'] for s in self.config.get('sites', [])}
                
                if not default_site_names.issubset(current_site_names):
                    reply = QMessageBox.question(
                        None,
                        "기본 설정 업데이트",
                        "새로운 기본 사이트 설정을 추가하시겠습니까?\n"
                        "기존 사이트 목록을 덮어쓰게 됩니다.",
                        QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
                        QMessageBox.StandardButton.No
                    )
                    if reply == QMessageBox.StandardButton.Yes:
                        self.config['sites'] = self.default_config['sites']
                        self.save_config()
            else:
                self.config = self.default_config.copy()
                self.save_config()
        except Exception as e:
            # 파일이 손상되었거나 다른 문제가 있을 경우 기본 설정으로 복구
            self.config = self.default_config.copy()
            self.save_config()
        
        return self.config
    
    def save_config(self):
        """설정 파일 저장"""
        try:
            with open(self.config_file, 'w', encoding='utf-8') as f:
                json.dump(self.config, f, ensure_ascii=False, indent=2)
        except Exception as e:
            print(f"설정 저장 실패: {e}")
    
    def get_sites(self) -> List[Dict]:
        return self.config.get("sites", [])
    
    def set_sites(self, sites: List[Dict]):
        self.config["sites"] = sites
        self.save_config()
    
    def get_check_interval(self) -> int:
        return self.config.get("check_interval", 10)
    
    def set_check_interval(self, interval: int):
        self.config["check_interval"] = interval
        self.save_config()
    
    def get_enable_sound(self) -> bool:
        return self.config.get("enable_sound", True)
    
    def set_enable_sound(self, enabled: bool):
        self.config["enable_sound"] = enabled
        self.save_config()