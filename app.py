#!/usr/bin/env python3
"""
쿠팡 거래명세서 PDF → 미니 영수증 변환기
로컬 웹 앱으로 드래그앤드롭 업로드 지원
"""

import re
import os
import sys
import webbrowser
import threading
import tempfile
from datetime import datetime
from flask import Flask, render_template, request, jsonify
import pdfplumber


def get_resource_path(relative_path):
    """PyInstaller 번들링 시 리소스 경로 처리"""
    if hasattr(sys, '_MEIPASS'):
        return os.path.join(sys._MEIPASS, relative_path)
    return os.path.join(os.path.abspath('.'), relative_path)


# Flask 앱 설정 (PyInstaller 호환)
template_folder = get_resource_path('templates')
app = Flask(__name__, template_folder=template_folder)
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024  # 16MB max

def parse_coupang_pdf(pdf_path: str) -> dict:
    """쿠팡 거래명세서 PDF에서 데이터 추출"""
    result = {
        'store': '쿠팡',
        'date': '',
        'items': [],
        'subtotal': 0,
        'shipping': 0,
        'discount': 0,
        'total': 0,
    }
    
    with pdfplumber.open(pdf_path) as pdf:
        text = ''
        for page in pdf.pages:
            text += page.extract_text() or ''
    
    lines = text.split('\n')
    
    # 거래일시 추출 - 상품 라인에서 찾기 (2026 01 02 형식)
    for line in lines:
        date_match = re.match(r'^(202\d)\s+(\d{2})\s+(\d{2})\s+\S', line)
        if date_match:
            year, month, day = date_match.groups()
            result['date'] = f"{year}.{month}.{day}"
            break
    
    # 상품 항목 추출 - 멀티라인 처리
    # 패턴1: 2026 01 02 상품명 수량 금액 (완전한 라인)
    # 패턴2: 상품명만 있는 라인 (이전 줄 계속)
    # 패턴3: 2026 01 02 수량 금액 (날짜+수량+금액만, 상품명은 이전 줄)
    
    pending_name_parts = []
    
    for i, line in enumerate(lines):
        line = line.strip()
        
        # 완전한 상품 라인: 날짜 + 상품명 + 수량 + 금액
        full_match = re.match(
            r'^202\d\s+\d{2}\s+\d{2}\s+(.+?)\s+(\d+)\s+([\d,]+)$',
            line
        )
        if full_match:
            name, qty, price = full_match.groups()
            # 수량이 1자리고 가격이 있으면 상품
            if len(qty) <= 2 and int(price.replace(',', '')) >= 100:
                result['items'].append({
                    'name': name.strip(),
                    'qty': int(qty),
                    'price': int(price.replace(',', ''))
                })
                pending_name_parts = []
                continue
        
        # 날짜 + 수량 + 금액만 있는 라인 (상품명은 이전 줄들에서)
        partial_match = re.match(
            r'^202\d\s+\d{2}\s+\d{2}\s+(\d+)\s+([\d,]+)$',
            line
        )
        if partial_match and pending_name_parts:
            qty, price = partial_match.groups()
            name = ' '.join(pending_name_parts)
            result['items'].append({
                'name': name.strip(),
                'qty': int(qty),
                'price': int(price.replace(',', ''))
            })
            pending_name_parts = []
            continue
        
        # 상품명 시작 (날짜 없이 텍스트로 시작, 다음 줄에 가격이 올 예정)
        # 숫자로 시작하지만 날짜 패턴이 아닌 경우 (예: "2019 하반기...")
        if not re.match(r'^202\d\s+\d{2}\s+\d{2}', line):
            # 요약 정보가 아니고, 헤더가 아닌 경우
            if not re.search(r'(합계|금액|거래일시|상품명|VAT|사업자|등록번호|상호|업태|종목|주소)', line):
                if line and len(line) > 2:
                    pending_name_parts.append(line)
    
    # 금액 정보 추출
    subtotal_match = re.search(r'총\s*거래액\s*합계\s*([\d,]+)', text)
    if subtotal_match:
        result['subtotal'] = int(subtotal_match.group(1).replace(',', ''))
    
    shipping_match = re.search(r'배송비\s*합계\s*([\d,]+)', text)
    if shipping_match:
        result['shipping'] = int(shipping_match.group(1).replace(',', ''))
    
    discount_match = re.search(r'할인금액\s*([\d,]+)', text)
    if discount_match:
        result['discount'] = int(discount_match.group(1).replace(',', ''))
    
    total_match = re.search(r'실제\s*총\s*결제\s*금액\s*([\d,]+)', text)
    if total_match:
        result['total'] = int(total_match.group(1).replace(',', ''))
    
    return result


def format_price(price: int) -> str:
    """금액을 천 단위 콤마로 포맷"""
    return f"{price:,}"


@app.route('/')
def index():
    """메인 페이지 - 드래그앤드롭 업로드"""
    return render_template('index.html')


@app.route('/upload', methods=['POST'])
def upload():
    """PDF 업로드 및 파싱"""
    if 'file' not in request.files:
        return jsonify({'error': '파일이 없습니다'}), 400
    
    file = request.files['file']
    if file.filename == '':
        return jsonify({'error': '파일이 선택되지 않았습니다'}), 400
    
    if not file.filename.lower().endswith('.pdf'):
        return jsonify({'error': 'PDF 파일만 지원합니다'}), 400
    
    # 임시 파일로 저장 (OS에 맞는 임시 디렉토리 사용)
    temp_path = os.path.join(tempfile.gettempdir(), 'receipt_temp.pdf')
    file.save(temp_path)
    
    try:
        data = parse_coupang_pdf(temp_path)
        return jsonify(data)
    except Exception as e:
        return jsonify({'error': f'PDF 파싱 오류: {str(e)}'}), 500
    finally:
        if os.path.exists(temp_path):
            os.remove(temp_path)


@app.route('/receipt')
def receipt():
    """영수증 프린트 페이지 (테스트용)"""
    return render_template('receipt.html')


# 템플릿에서 사용할 필터
app.jinja_env.filters['price'] = format_price


if __name__ == '__main__':
    port = 5000
    url = f'http://localhost:{port}'
    
    print("🧾 쿠팡 영수증 변환기")
    print(f"   {url} 에서 접속하세요")
    print("   Ctrl+C로 종료")
    
    # 1.5초 후 브라우저 자동 열기
    def open_browser():
        import time
        time.sleep(1.5)
        webbrowser.open(url)
    
    threading.Thread(target=open_browser, daemon=True).start()
    
    # 프로덕션 모드로 실행 (경고 메시지 숨김)
    import logging
    log = logging.getLogger('werkzeug')
    log.setLevel(logging.ERROR)
    
    app.run(host='127.0.0.1', port=port, debug=False)
