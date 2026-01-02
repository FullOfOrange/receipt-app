@echo off
chcp 65001 > nul
echo ========================================
echo  쿠팡 영수증 변환기 - Windows 빌드
echo ========================================
echo.

REM Python 확인
python --version > nul 2>&1
if errorlevel 1 (
    echo [오류] Python이 설치되어 있지 않습니다.
    echo        https://www.python.org/downloads/ 에서 설치하세요.
    echo        설치 시 "Add Python to PATH" 체크 필수!
    pause
    exit /b 1
)

echo [1/3] 필요한 패키지 설치 중...
pip install flask pdfplumber pyinstaller --quiet

echo [2/3] exe 파일 생성 중... (2-3분 소요)
pyinstaller --noconfirm --onefile ^
    --name "CoupangReceipt" ^
    --add-data "templates;templates" ^
    --hidden-import "pdfplumber" ^
    --hidden-import "pdfminer" ^
    --hidden-import "pdfminer.pdfinterp" ^
    --hidden-import "pdfminer.converter" ^
    --hidden-import "pdfminer.layout" ^
    --hidden-import "pdfminer.pdfpage" ^
    --hidden-import "charset_normalizer" ^
    app.py

if errorlevel 1 (
    echo [오류] 빌드 실패
    pause
    exit /b 1
)

echo [3/3] 정리 중...
move dist\CoupangReceipt.exe . > nul 2>&1
rmdir /s /q build > nul 2>&1
rmdir /s /q dist > nul 2>&1
del CoupangReceipt.spec > nul 2>&1

echo.
echo ========================================
echo  빌드 완료!
echo  CoupangReceipt.exe 파일이 생성되었습니다.
echo ========================================
echo.
pause
