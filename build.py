import subprocess
import os

# 실행 파일 이름
EXE_NAME = "main.exe"

# 실행 중인 프로세스 강제 종료
def terminate_process(exe_name):
    try:
        # /F: 강제 종료, /IM: 이미지 이름
        subprocess.run(["taskkill", "/F", "/IM", exe_name], check=True, capture_output=True, text=True)
        print(f"'{exe_name}' 프로세스를 종료했습니다.")
    except subprocess.CalledProcessError as e:
        # 프로세스가 실행 중이 아닐 때 발생하는 오류는 무시
        if "not found" in e.stderr.lower():
            print(f"'{exe_name}' 프로세스가 실행 중이 아닙니다.")
        else:
            print(f"프로세스 종료 중 오류 발생: {e.stderr}")

# 빌드 전 프로세스 종료
terminate_process(EXE_NAME)

# Command to build the executable
build_command = [
    r".\venv\Scripts\pyinstaller.exe",
    "--onefile",
    "--windowed",
    "--add-data", "resources;resources",
    "--add-data", "ui;ui",
    "--add-data", "config.json;.",
    "main.py"
]

# Run the build command
subprocess.run(build_command)
