import os
import csv
from pathlib import Path
from datetime import datetime

APP_DATA_PATH = Path(os.getenv('APPDATA')) / "SiteKeepAlive"
HISTORY_FILE = APP_DATA_PATH / "history.csv"

def get_history_file() -> Path:
    """이력 파일의 경로를 반환합니다."""
    APP_DATA_PATH.mkdir(exist_ok=True)
    return HISTORY_FILE

def add_history(url: str, reason: str):
    """이력 파일에 한 줄을 추가합니다."""
    file_exists = get_history_file().exists()
    
    with open(get_history_file(), 'a', newline='', encoding='utf-8') as f:
        writer = csv.writer(f)
        if not file_exists:
            writer.writerow(["timestamp", "url", "reason"])
        
        timestamp = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        writer.writerow([timestamp, url, reason])

def get_history() -> list:
    """이력 파일의 모든 내용을 읽어 최신순으로 반환합니다."""
    if not get_history_file().exists():
        return []
    
    with open(get_history_file(), 'r', newline='', encoding='utf-8') as f:
        reader = csv.reader(f)
        header = next(reader)  # Skip header
        try:
            # BOM이 있는 경우 처리
            if header[0].startswith('\ufeff'):
                header[0] = header[0][1:]
        except IndexError:
            return [] # 파일이 비어있는 경우
            
        history = list(reader)

    return sorted(history, key=lambda row: row[0], reverse=True)
