# Dividend Tracker

Django 기반 배당 포트폴리오 관리 앱. 종목(Ticker)·보유 내역(Holding)·배당 이력(Dividend)을 기록하고, 보유 자산의 **월별 배당 수익(Monthly Income Projection)** 과 수익률을 자동 계산합니다.

---

## 1. 주요 기능

| 영역 | 설명 |
| --- | --- |
| 종목 관리 | 심볼·종목명·현재가·메모 등록/수정/삭제 |
| 보유 관리 | 종목별 매수 로트(주식수, 평균단가, 매수일) 기록 (한 종목에 여러 로트 가능) |
| 배당 관리 | 배당 이벤트(주당 금액, 배당주기, 배당락일, 지급일) 기록 |
| 대시보드 | 총 투자금·평가금·**월간 예상 배당**·연간 배당·현재 수익률·YoC를 한 화면에 |
| 관리자 페이지 | Django Admin으로 모든 데이터를 직접 편집 가능 (`/admin/`) |

---

## 2. 기술 스택

- **Backend**: Django 6.0.4
- **DB**: SQLite (`db.sqlite3`, `BASE_DIR` 직속)
- **Frontend**: Django Templates + Bootstrap 5 (CDN)
- **Python**: 3.14
- **외부 API 없음** — 가격·배당 데이터는 모두 수동 입력

---

## 3. 프로젝트 구조

```
claude_code_practice/
├── manage.py
├── db.sqlite3                    # 마이그레이션 시 생성
├── venv/                         # 가상환경
├── dividend_tracker/             # 프로젝트 패키지
│   ├── settings.py               # INSTALLED_APPS에 'tracker' 등록, KST 타임존
│   ├── urls.py                   # /admin/ + tracker.urls 마운트
│   └── ...
└── tracker/                      # 앱
    ├── models.py                 # Ticker / Holding / Dividend
    ├── forms.py                  # ModelForm + Bootstrap 적용
    ├── views.py                  # 대시보드 + CBV CRUD
    ├── urls.py                   # 네임스페이스: tracker:*
    ├── admin.py                  # 3개 모델 admin 등록
    ├── migrations/0001_initial.py
    └── templates/tracker/
        ├── base.html             # 네비게이션·Bootstrap
        ├── dashboard.html        # KPI 카드 + 보유 목록 + 배당 일정
        ├── _form.html            # 공용 폼 베이스
        ├── _confirm_delete.html  # 공용 삭제확인 베이스
        ├── ticker_list.html / ticker_detail.html
        ├── ticker_form.html / ticker_confirm_delete.html
        ├── holding_list.html / holding_form.html / holding_confirm_delete.html
        └── dividend_list.html / dividend_form.html / dividend_confirm_delete.html
```

---

## 4. 설치 및 실행

### 4.1. 최초 설치

```bash
# 의존성 설치 (이미 venv가 만들어져 있다면 생략)
python -m venv venv
venv/Scripts/python.exe -m pip install --upgrade pip
venv/Scripts/python.exe -m pip install Django

# DB 초기화
venv/Scripts/python.exe manage.py migrate

# 관리자 계정 생성 (/admin/ 접속용)
venv/Scripts/python.exe manage.py createsuperuser
```

### 4.2. 개발 서버 실행

```bash
venv/Scripts/python.exe manage.py runserver
```

브라우저에서 다음 주소로 접속:

| URL | 설명 |
| --- | --- |
| http://127.0.0.1:8000/ | 대시보드 |
| http://127.0.0.1:8000/tickers/ | 종목 목록 |
| http://127.0.0.1:8000/holdings/ | 보유 목록 |
| http://127.0.0.1:8000/dividends/ | 배당 목록 |
| http://127.0.0.1:8000/admin/ | Django 관리자 |

---

## 5. 사용 매뉴얼 (입력 순서가 중요)

`Holding`과 `Dividend`는 모두 `Ticker`를 참조하므로 **반드시 종목 → 배당 → 보유 순서**로 입력합니다.

### 5.1. 종목 추가 (Tickers)

1. 상단 메뉴 **Tickers → + New Ticker**
2. 입력 항목
   - **Symbol**: 거래 심볼 (예: `AAPL`, `O`, `SCHD`) — 자동 대문자
   - **Name**: 종목명 (선택)
   - **Current price**: 현재가 (수익률 계산용)
   - **Notes**: 메모 (선택)
3. 저장 후 목록 화면에 **Annual Div/Share**과 **Yield**가 표시됨 — 단 배당이 등록되어야 값이 채워짐

### 5.2. 배당 추가 (Dividends)

1. **Dividends → + New Dividend**
2. 입력 항목
   - **Ticker**: 위에서 만든 종목 선택
   - **Amount per share**: 1회 지급 주당 배당금 (예: 분기배당이면 분기당 금액)
   - **Ex-dividend date**: 배당락일
   - **Pay date**: 지급일 (배당락일 이후여야 함 — 폼에서 검증)
   - **Frequency**: `Monthly` / `Quarterly` / `Semi-Annual` / `Annual`
3. **여러 건 등록 시 가장 최근 `pay_date`의 항목**이 연환산 계산에 사용됨

### 5.3. 보유 추가 (Holdings)

1. **Holdings → + New Holding**
2. 입력 항목
   - **Ticker**: 종목 선택
   - **Shares**: 보유 주식 수 (소수점 4자리까지)
   - **Cost basis**: 평균 매수단가 (1주당)
   - **Purchase date**: 매수일
3. 동일 종목을 여러 로트로 나눠 입력 가능 — 대시보드에서는 합산 표시

### 5.4. 대시보드 읽는 법

| 카드 | 의미 |
| --- | --- |
| **Monthly Income** | 보유 자산 기준 **월간 예상 배당** (연환산 ÷ 12) |
| Annual Income | 연간 예상 배당 합계 |
| Market Value | 평가금액 = Σ (보유주식수 × 현재가) |
| Total Cost | 총 투자원금 = Σ (보유주식수 × 평균단가) |
| Portfolio Yield | 평가금액 기준 현재 배당수익률 |
| Yield on Cost | **YoC** — 원금 기준 배당수익률 |

하단 표
- **Holdings**: 로트별 평가/배당 상세
- **Upcoming / Recent Dividend Pay Dates**: 등록된 배당 이벤트 최근 10건

---

## 6. 데이터 모델

### `Ticker`
| 필드 | 타입 | 비고 |
| --- | --- | --- |
| symbol | CharField(unique=True) | 저장 시 대문자 변환 |
| name | CharField(blank) | |
| current_price | Decimal(12,4) | ≥ 0 |
| notes | TextField(blank) | |
| created_at / updated_at | auto | |

### `Holding`
| 필드 | 타입 | 비고 |
| --- | --- | --- |
| ticker | FK → Ticker | CASCADE |
| shares | Decimal(14,4) | > 0 |
| cost_basis | Decimal(12,4) | 1주당 평균단가, ≥ 0 |
| purchase_date | DateField | |

### `Dividend`
| 필드 | 타입 | 비고 |
| --- | --- | --- |
| ticker | FK → Ticker | CASCADE |
| amount_per_share | Decimal(10,4) | ≥ 0 |
| ex_date | DateField | 배당락일 |
| pay_date | DateField | 지급일, ≥ ex_date |
| frequency | Choice | monthly/quarterly/semi_annual/annual |

---

## 7. 계산 공식

```
periods_per_year = { monthly:12, quarterly:4, semi_annual:2, annual:1 }

# Ticker
annual_dividend_per_share = latest_dividend.amount_per_share × periods_per_year[latest.frequency]
current_yield (%)        = annual_dividend_per_share / current_price × 100

# Holding
annual_income   = shares × ticker.annual_dividend_per_share
monthly_income  = annual_income / 12
yield_on_cost % = ticker.annual_dividend_per_share / cost_basis × 100

# Portfolio (Dashboard)
total_cost       = Σ holding.shares × holding.cost_basis
market_value     = Σ holding.shares × ticker.current_price
annual_income    = Σ holding.annual_income
monthly_income   = annual_income / 12
portfolio_yield% = annual_income / market_value × 100
yield_on_cost  % = annual_income / total_cost   × 100
```

> **Note**: 배당 연환산은 “가장 최근 등록된 배당의 주기”를 그대로 쓴다. 분기배당 종목이 특별배당을 한 건 추가했다면 그 건이 최신이 되어 계산이 왜곡될 수 있다 — 정기 배당으로 다시 한 건 등록해 갱신하거나 Admin에서 `pay_date` 를 조정하면 된다.

---

## 8. 관리자 페이지 (`/admin/`)

`createsuperuser`로 만든 계정으로 로그인.

- **Tickers**: 검색 가능 (`symbol`, `name`)
- **Holdings**: ticker autocomplete + `purchase_date` 기준 계층 필터
- **Dividends**: `frequency`/`ticker` 필터 + `pay_date` 계층 필터

대량 입력이나 데이터 정정에는 Admin이 빠르다.

---

## 9. 향후 확장 포인트

- 가격/배당 자동 수집(yfinance 등) — `tracker/services.py`에 fetcher 인터페이스를 추가하면 됨
- DRF 기반 JSON API
- 통화 다중화(현재는 부호 없는 `$` 표시 고정)
- 차트(월별 누적 배당, 종목별 비중)
- PostgreSQL/MySQL로의 DB 전환 — `dividend_tracker/settings.py`의 `DATABASES`만 수정
