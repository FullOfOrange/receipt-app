#!/bin/bash
# 쿠팡 영수증 변환기 실행 스크립트

cd "$(dirname "$0")"

# 의존성 확인 및 설치
if ! python3 -c "import flask, pdfplumber" 2>/dev/null; then
    echo "📦 필요한 패키지를 설치합니다..."
    pip3 install -r requirements.txt
fi

echo ""
echo "🧾 쿠팡 영수증 변환기"
echo "   브라우저에서 http://localhost:8081 접속"
echo "   종료: Ctrl+C"
echo ""

python3 app.py
