import logging
import os
from pathlib import Path
from datetime import datetime
import sys

def setup_logger():
    """로거 설정"""
    app_data_path = Path(os.getenv('APPDATA')) / "SiteKeepAlive"
    log_path = app_data_path / "logs"
    log_path.mkdir(exist_ok=True)
    
    # 로그 파일명 (7일치 보관)
    log_file = log_path / f"site_monitor_{datetime.now().strftime('%Y%m%d')}.log"
    
    logger = logging.getLogger("SiteKeepAlive")
    logger.setLevel(logging.INFO)
    
    # 파일 핸들러
    file_handler = logging.FileHandler(log_file, encoding='utf-8')
    file_handler.setLevel(logging.INFO)
    
    # 콘솔 핸들러
    console_handler = logging.StreamHandler(sys.stdout)
    console_handler.setLevel(logging.INFO)
    
    # 포맷터
    formatter = logging.Formatter(
        '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
    )
    file_handler.setFormatter(formatter)
    console_handler.setFormatter(formatter)
    
    logger.addHandler(file_handler)
    logger.addHandler(console_handler)
    
    return logger