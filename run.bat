@echo off
chcp 65001 > nul
title 쿠팡 영수증 변환기

REM Python 확인
python --version > nul 2>&1
if errorlevel 1 (
    echo Python이 설치되어 있지 않습니다.
    echo https://www.python.org/downloads/ 에서 설치하세요.
    pause
    exit /b 1
)

REM 의존성 설치 확인
python -c "import flask, pdfplumber" 2>nul
if errorlevel 1 (
    echo 필요한 패키지를 설치합니다...
    pip install flask pdfplumber --quiet
)

REM 앱 실행
python app.py
