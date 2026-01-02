# 🧾 쿠팡 영수증 변환기

쿠팡 거래명세서 PDF를 다이어리에 붙이기 좋은 작은 영수증 형태로 변환합니다.

---

## 🪟 Windows 사용법

### 방법 1: GitHub에서 exe 다운로드 (가장 쉬움)

[Releases](../../releases) 페이지에서 `CoupangReceipt.exe` 다운로드 후 바로 실행!

### 방법 2: exe 파일 직접 빌드

```
1. Python 설치 (https://www.python.org/downloads/)
   ⚠️ 설치 시 "Add Python to PATH" 반드시 체크!

2. build.bat 더블클릭

3. 생성된 CoupangReceipt.exe를 원하는 곳에 복사해서 사용
```

### 방법 3: 스크립트로 직접 실행

```
1. Python 설치
2. run.bat 더블클릭
```

---

## 🚀 GitHub Actions로 빌드하기 (맥/리눅스 사용자)

맥에서는 Windows exe를 직접 만들 수 없지만, GitHub Actions를 이용하면 가능합니다.

### 설정 방법

```bash
# 1. GitHub 저장소 생성 후 푸시
git init
git add .
git commit -m "Initial commit"
git remote add origin https://github.com/YOUR_USERNAME/receipt-app.git
git push -u origin main
```

### 빌드 실행

**수동 빌드:**
1. GitHub 저장소 → Actions 탭
2. "Build Windows EXE" 워크플로우 선택
3. "Run workflow" 버튼 클릭
4. 완료 후 Artifacts에서 `CoupangReceipt-Windows.zip` 다운로드

**자동 빌드 (릴리스):**
```bash
git tag v1.0.0
git push origin v1.0.0
```
→ 자동으로 빌드되어 Releases 페이지에 exe 첨부됨

---

## 🍎 macOS / Linux 사용법

```bash
pip3 install -r requirements.txt
./run.sh
# 또는
python3 app.py
```

브라우저에서 http://localhost:5000 접속

---

## 사용 방법

1. 쿠팡에서 거래명세서 PDF 다운로드
2. 앱 실행 (브라우저 자동 열림)
3. PDF 드래그앤드롭 또는 클릭하여 선택
4. 영수증 미리보기 확인
5. 프린트 버튼 클릭

## 프린트 설정 권장

- **용지 크기**: 사용자 정의 70mm x 자동
- **여백**: 최소
- **배율**: 100%

## 파일 구조

```
receipt-app/
├── app.py              # Flask 앱 + PDF 파싱 로직
├── requirements.txt    # 의존성
├── run.sh              # macOS/Linux 실행
├── run.bat             # Windows 실행
├── build.bat           # Windows exe 빌드
└── templates/
    └── index.html      # 웹 UI
```

## 지원 형식

- 쿠팡 거래명세서 PDF (mc.coupang.com에서 다운로드)
