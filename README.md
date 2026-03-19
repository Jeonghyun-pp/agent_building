# AI Agent Workshop — 나만의 Agent 만들기

## 이 실습은 뭔가요?

AI Agent란, **스스로 판단하고 도구(Tool)를 사용해서 문제를 해결하는 AI**입니다.
이 실습에서는 직접 Agent를 만들어보고, 브라우저에서 Agent가 생각하고 행동하는 과정을 실시간으로 관찰합니다.

여러분이 직접 정의하는 3가지:

| 구성 요소 | 설명 | 비유 |
|-----------|------|------|
| **System Prompt** | Agent에게 "너는 어떤 전문가야"라고 알려주는 역할 지시서 | 신입사원에게 주는 업무 매뉴얼 |
| **Tool** | Agent가 실제로 사용할 수 있는 도구 (계산, 판정 등) | 계산기, 규격표, 견적서 양식 |
| **Knowledge Base** | Agent가 참고하는 전문 지식 데이터 (이미 준비됨) | 참고 자료집 |

---

## 사전 준비

### 1) Python 설치 확인

터미널(명령 프롬프트)을 열고 아래 명령어를 입력하세요.

```bash
python --version
```

`Python 3.10.x` 이상이 출력되면 됩니다.
만약 `python`을 찾을 수 없다고 나오면, [python.org](https://www.python.org/downloads/)에서 설치하세요.

> **Windows 사용자**: 설치 시 **"Add Python to PATH"** 체크박스를 반드시 체크하세요.

### 2) 터미널에서 프로젝트 폴더로 이동

```bash
cd 프로젝트폴더경로
```

예시:
```bash
cd C:\Users\내이름\Desktop\agent_building
```

### 3) 필요한 라이브러리 설치

```bash
pip install -r requirements.txt
```

아래와 비슷한 메시지가 나오면 성공입니다:
```
Successfully installed fastapi uvicorn openai langchain-openai langgraph ...
```

> **API 키**: `config.py`의 `OPENROUTER_API_KEY`는 강사가 사전에 세팅합니다.
> 직접 수정하지 마세요.

---

## 실습 시작하기 (단계별 가이드)

### STEP 1. 팀 주제 세팅하기

팀에 배정된 번호에 맞는 명령어를 터미널에 입력하세요.

| 팀 | 주제 | 터미널에 입력할 명령어 |
|----|------|----------------------|
| 1 | 품질관리(QC) 봇 | `python setup.py 1` |
| 2 | SaaS 요금 상담봇 | `python setup.py 2` |
| 3 | 마케팅 성과 분석봇 | `python setup.py 3` |
| 4 | 견적 산출봇 | `python setup.py 4` |
| 5 | 건축 자재 계산봇 | `python setup.py 5` |

이 명령어를 실행하면, `topics/` 폴더에서 해당 주제의 파일 3개(`agent.py`, `tools.py`, `knowledge.py`)가 프로젝트 루트로 복사됩니다.

**세팅 성공 화면:**
```
  주제 3: 마케팅 성과 분석봇
  -----------------------------------
    topics/3_marketing/agent.py  →  agent.py
    topics/3_marketing/tools.py  →  tools.py
    topics/3_marketing/knowledge.py  →  knowledge.py
  -----------------------------------
  세팅 완료! 이제 agent.py 와 tools.py 의 TODO를 채우세요.
```

---

### STEP 2. 코드 편집하기 (TODO 3개 채우기)

코드 에디터(VS Code 등)에서 프로젝트 폴더를 열고, `agent.py`와 `tools.py` 두 파일을 편집합니다.
`#TODO` 를 검색하면 수정할 곳 3군데를 쉽게 찾을 수 있습니다.

---

#### TODO 1 — Agent 이름과 시스템 프롬프트 작성 (agent.py)

`agent.py` 파일을 열면 아래 부분이 비어 있습니다:

```python
AGENT_NAME = ""  #TODO 1-1: Agent 이름을 지어주세요

SYSTEM_PROMPT = """

"""  #TODO 1-2: 시스템 프롬프트를 작성하세요
```

**이렇게 채우세요:**

```python
AGENT_NAME = "마케팅 분석관"

SYSTEM_PROMPT = """
너는 마케팅 성과 분석 전문가야.

[행동 규칙]
1. 사용자가 캠페인 데이터를 주면, 반드시 search_knowledge 도구로 관련 기준을 먼저 조회해.
2. 조회한 기준을 바탕으로 calculate_metrics 도구를 사용해서 정확한 지표를 계산해.
3. 계산 결과를 알기 쉽게 정리해서 한국어로 답변해.
4. 절대로 도구 없이 숫자를 추측하지 마.
"""
```

**시스템 프롬프트 작성 팁:**
- "너는 OO 전문가야" → Agent의 역할을 명확히
- "반드시 OO 도구를 사용해" → 이 문장이 없으면 Agent가 도구 없이 대충 대답합니다!
- "한국어로 답변해" → 언어 지정

---

#### TODO 2 — Tool 함수 구현 (tools.py)

`tools.py` 파일을 열면 아래처럼 **함수 껍데기**가 준비되어 있습니다:

```python
@tool
def calculate_metrics(spend: float, revenue: float, clicks: int, conversions: int) -> str:
    """캠페인 데이터를 기반으로 마케팅 핵심 지표를 계산합니다."""
    return "지표 계산 로직을 구현하세요"  # ← 이 줄을 실제 로직으로 교체!
```

**이렇게 채우세요:**

```python
@tool
def calculate_metrics(spend: float, revenue: float, clicks: int, conversions: int) -> str:
    """캠페인 데이터(광고비, 매출, 클릭수, 전환수)를 기반으로 마케팅 핵심 지표를 계산합니다."""
    roas = (revenue / spend) * 100 if spend > 0 else 0
    cpa = spend / conversions if conversions > 0 else 0
    cvr = (conversions / clicks) * 100 if clicks > 0 else 0
    cpc = spend / clicks if clicks > 0 else 0

    return (
        f"ROAS: {roas:.1f}%\n"
        f"CPA: {cpa:,.0f}원\n"
        f"CVR: {cvr:.2f}%\n"
        f"CPC: {cpc:,.0f}원"
    )
```

**Tool 작성 규칙 (중요!):**

```python
@tool                                          # 1. 반드시 @tool 데코레이터
def 함수이름(파라미터: 타입) -> str:            # 2. 파라미터 이름과 타입을 정확히
    """이 도구의 설명 (LLM이 읽습니다)"""       # 3. 반드시 docstring 작성
    # 계산 로직                                 # 4. 실제 로직 구현
    return "결과 문자열"                        # 5. 문자열로 반환
```

> **왜 이게 중요한가요?**
> Agent(AI)는 Tool의 **함수 이름, 파라미터 이름, docstring만** 읽고 "이 도구를 써야겠다"고 판단합니다.
> 정의가 부실하면 Agent가 도구를 제대로 사용하지 못하고 무한 루프에 빠집니다.

**엄밀한 정의 vs 부실한 정의:**

| | 엄밀한 정의 | 부실한 정의 |
|---|---|---|
| 파라미터 | `product: str, spec_type: str, measurement: float` | `product: str, measurement: float` (spec_type 누락) |
| docstring | "측정값을 규격과 비교하여 합격/불합격을 판정합니다" | "제품을 검사합니다" |
| 결과 | Agent가 정확한 파라미터를 넘겨서 판정 성공 | Agent가 어떤 항목을 검사할지 몰라서 실패 → 재시도 → 무한 루프 |

---

#### TODO 2 확장 — Tool 추가하기 (선택)

기본 제공된 Tool 1개 외에, 주제별로 2개의 Tool을 더 만들 수 있습니다.

**추가 방법 3단계:**

**1단계)** `tools.py`에 새 함수를 추가:
```python
@tool
def grade_performance(metric_name: str, metric_value: float, benchmark_value: float) -> str:
    """벤치마크 대비 성과 등급을 판정합니다."""
    ratio = metric_value / benchmark_value if benchmark_value > 0 else 0
    if ratio >= 1.2:
        grade = "A (우수)"
    elif ratio >= 1.0:
        grade = "B (양호)"
    elif ratio >= 0.8:
        grade = "C (보통)"
    else:
        grade = "D (미흡)"
    return f"{metric_name} 등급: {grade} (벤치마크 대비 {ratio:.0%})"
```

**2단계)** `agent.py` 상단의 import에 추가:
```python
from tools import calculate_metrics, grade_performance  # ← 새 Tool 추가
```

**3단계)** `agent.py`의 tools 리스트에 등록:
```python
tools = [search_knowledge, calculate_metrics, grade_performance]  # ← 새 Tool 추가
```

---

#### TODO 3 — 테스트 요청 작성 (agent.py)

`agent.py` 하단에 Agent에게 보낼 첫 번째 요청을 작성합니다:

```python
USER_REQUEST = ""  #TODO 3: Agent에게 보낼 요청을 작성하세요
```

**이렇게 채우세요:**

```python
USER_REQUEST = "네이버 검색광고에 200만원 썼고, 클릭 5000번, 전환 120건, 매출 800만원. 성과 분석해줘"
```

> 이 요청은 기본값이며, 브라우저 UI에서 다른 요청으로 언제든 바꿀 수 있습니다.

---

### STEP 3. 실행하고 확인하기

터미널에서 아래 명령어를 실행합니다:

```bash
python run.py
```

**성공하면 이런 메시지가 나옵니다:**
```
  AI Agent Workshop
  ----------------------------------------
  Agent:  마케팅 분석관
  Model:  openai/gpt-4o-mini
  Tools:  search_knowledge, calculate_metrics
  ----------------------------------------
  >>> http://localhost:8000 <<<
```

**브라우저에서 `http://localhost:8000` 을 열면** Agent 실행 UI가 나타납니다.

---

### STEP 4. 브라우저에서 Agent 실행하기

1. 화면 오른쪽 상단의 **입력창**에 요청이 자동으로 채워져 있습니다 (TODO 3에서 작성한 내용)
2. **[실행]** 버튼을 클릭하면 Agent가 동작을 시작합니다
3. 실시간으로 Agent의 사고 과정이 로그로 표시됩니다:

```
👤 User    → 여러분의 요청
🧠 Think   → AI가 상황을 분석하고, 어떤 Tool을 쓸지 판단
⚡ Act     → Tool을 호출 (함수명과 파라미터가 표시됨)
👁️ Observe → Tool의 반환값을 확인
   ↑ 아직 답변이 부족하면 Think으로 돌아가 반복
💬 Answer  → 최종 답변 생성
```

4. 화면 왼쪽 패널에서 System Prompt, Knowledge Base, 등록된 Tools를 확인할 수 있습니다
5. **코드를 수정한 후에는** 브라우저에서 [초기화] 버튼을 누르면 수정 내용이 자동 반영됩니다 (서버 재시작 불필요!)

---

## 주제별 미션 & Tool 목록

### 1. 품질관리(QC) 봇

> **미션**: 측정값을 입력하면 합격/불합격을 판정하고, 불합격 시 원인과 조치를 안내하라

- Knowledge: 제품 4종의 규격/공차, 불량 유형 6종, 공정능력 기준
- 만들 Tool (3개):

| Tool | 파라미터 | 역할 |
|------|---------|------|
| `judge_quality` | `product: str, spec_type: str, measurement: float` | 측정값 합격/불합격 판정 |
| `calculate_cpk` | `mean: float, std_dev: float, usl: float, lsl: float` | 공정능력지수(Cpk) 계산 |
| `calculate_defect_rate` | `total: int, defects: int` | 불량률 계산 + 등급 판정 |

- 핵심: `judge_quality`에서 `spec_type`이 빠지면 "길이"인지 "외경"인지 구분 불가 → 판정 실패

**예시 요청:**
```
A-100 볼트의 길이를 쟀더니 10.08mm가 나왔어. 합격이야?
B-200 너트의 내경 불량이 자꾸 나와. 원인이 뭘까?
이번 달 A-100 생산 1000개 중 불량 23개, 불량률 분석해줘
```

---

### 2. SaaS 요금 상담봇

> **미션**: 고객 조건을 듣고 최적 플랜을 추천하고 정확한 비용을 산출하라

- Knowledge: 4개 플랜, 할인 정책 4종, 애드온 4종, 결제/환불 정책
- 만들 Tool (3개):

| Tool | 파라미터 | 역할 |
|------|---------|------|
| `calculate_cost` | `plan: str, users: int, months: int, annual: bool` | 할인 적용 비용 계산 |
| `recommend_plan` | `required_feature: str, users: int` | 조건 기반 최적 플랜 추천 |
| `calculate_addon` | `addon_name: str, plan: str, users: int` | 애드온 추가 비용 계산 |

- 핵심: `calculate_cost`에서 `annual` 빠지면 연간결제 할인 적용 여부를 모름 → 금액 오류

**예시 요청:**
```
우리 팀 25명인데 간트차트 필요하고 보안 팩도 추가하고 싶어. 연간결제 총 비용?
Pro 플랜 40명, 연간결제하면 할인 얼마나 돼?
월 예산 50만원인데 최대 몇 명까지 쓸 수 있어?
```

---

### 3. 마케팅 성과 분석봇

> **미션**: 캠페인 데이터를 입력하면 핵심 지표를 계산하고, 벤치마크 대비 등급을 매겨라

- Knowledge: 지표 정의 6종, 채널별 벤치마크 8개, 등급 기준, 개선 가이드
- 만들 Tool (3개):

| Tool | 파라미터 | 역할 |
|------|---------|------|
| `calculate_metrics` | `spend: float, revenue: float, clicks: int, conversions: int` | ROAS/CPA/CVR/CPC 산출 |
| `grade_performance` | `metric_name: str, metric_value: float, benchmark_value: float` | 벤치마크 대비 등급 판정 |
| `simulate_target` | `target_metric: str, target_value: float, spend: float, clicks: int` | 목표 달성 역계산 |

- 핵심: `calculate_metrics`에 4개 파라미터 모두 필요. 하나라도 빠지면 지표 산출 불가

**예시 요청:**
```
네이버 검색광고에 200만원 썼고, 클릭 5000번, 전환 120건, 매출 800만원. 성과 분석해줘
인스타 광고 CTR이 1.8%인데 이커머스 평균 대비 어때?
광고비 300만원으로 ROAS 400% 달성하려면 매출이 얼마 나와야 해?
```

---

### 4. 견적 산출봇

> **미션**: 자재와 수량을 입력하면 할인/부가세 포함 총 견적가를 산출하라

- Knowledge: 바닥재 5종, 벽재 6종, 타일 3종, 도장 2종, 할인 정책
- 만들 Tool (3개):

| Tool | 파라미터 | 역할 |
|------|---------|------|
| `calculate_item` | `material_name: str, unit_price: int, labor_price: int, quantity: float` | 단일 항목 자재비+공임비 |
| `apply_discount` | `total_material_cost: int` | 자재비 기준 할인 금액 계산 |
| `summarize_quote` | `total_material_cost: int, total_labor_cost: int, discount_amount: int` | 최종 합산+부가세+총액 |

- 핵심: 할인은 자재비에만 적용, 공임비는 할인 미적용. 부가세는 할인 후 금액에 10%

**예시 요청:**
```
거실 원목마루 30평이랑 욕실 벽타일 15㎡ 시공 견적 내줘
합판 50장이랑 석고보드 80장 필요한데 총 얼마야?
총 예산 500만원인데 원목마루 몇 평까지 가능해?
```

---

### 5. 건축 자재 계산봇

> **미션**: 시공 면적과 자재 종류를 입력하면 필요 수량(손실분 포함)과 비용을 산출하라

- Knowledge: 벽돌 4종, 콘크리트 3종, 지붕재 3종, 단열재 4종, 목재 3종, 철근 3종
- 만들 Tool (3개):

| Tool | 파라미터 | 역할 |
|------|---------|------|
| `calculate_material` | `area_m2: float, unit_per_m2: float, unit_price: float, loss_rate: float` | 면적 기반 수량+비용 |
| `calculate_volume` | `length_m: float, width_m: float, thickness_m: float, unit_price_per_m3: float, loss_rate: float` | 체적 기반 계산 (콘크리트) |
| `convert_unit` | `value: float, from_unit: str, to_unit: str` | 단위 변환 (평↔㎡, ㎥↔대) |

- 핵심: `loss_rate`(할증률) 빠뜨리면 현장에서 자재 부족. 자재는 올림 처리 필수

**예시 요청:**
```
벽면 45㎡에 시멘트벽돌 몇 장 필요해?
콘크리트 타설, 가로 10m × 세로 8m × 두께 15cm, 레미콘 몇 대야?
외벽 단열재 100㎡, 압출법이랑 비드법 비용 비교해줘
```

---

## 자주 묻는 질문 (FAQ)

### Q. `pip install`이 안 돼요
```bash
# pip 대신 pip3 사용
pip3 install -r requirements.txt

# 또는 python -m pip 사용
python -m pip install -r requirements.txt
```

### Q. `python run.py` 했는데 에러가 나요
흔한 원인:
- `python setup.py [번호]`를 먼저 실행했는지 확인하세요
- `agent.py`에 문법 오류(따옴표 안 닫기, 들여쓰기 오류 등)가 없는지 확인하세요
- 에러 메시지를 읽어보면 어떤 파일의 몇 번째 줄에서 문제인지 알 수 있습니다

### Q. Agent가 Tool을 안 쓰고 대충 대답해요
시스템 프롬프트에 **"반드시 Tool을 사용해서 답변해"** 라는 지시가 빠졌을 가능성이 높습니다.
`SYSTEM_PROMPT`에 명시적으로 Tool 사용을 지시하세요.

### Q. Agent가 무한 루프에 빠져요
Tool의 파라미터 정의가 부실할 때 발생합니다.
- 파라미터 이름과 타입이 정확한지 확인
- docstring이 도구의 역할을 명확히 설명하는지 확인
- Tool이 `agent.py`의 tools 리스트에 등록되어 있는지 확인

### Q. 코드를 수정했는데 반영이 안 돼요
브라우저에서 **[초기화]** 버튼을 누르세요. 서버가 자동으로 최신 코드를 다시 읽어옵니다.
(`python run.py`를 다시 실행할 필요 없습니다)

### Q. 브라우저에서 http://localhost:8000 이 안 열려요
- 터미널에서 `python run.py`가 실행 중인지 확인하세요
- 다른 프로그램이 8000번 포트를 사용하고 있을 수 있습니다

---

## 파일 구조

```
프로젝트 폴더/
│
│  [여러분이 편집할 파일]
├── agent.py            ← TODO 1, 3: Agent 이름 / 시스템 프롬프트 / 요청
├── tools.py            ← TODO 2: Tool 함수 구현
│
│  [수정하지 않는 파일]
├── knowledge.py        ← Knowledge Base 데이터 (주제별 자동 세팅됨)
├── config.py           ← API 설정 (강사 세팅)
├── rag.py              ← RAG 검색 엔진
├── run.py              ← 웹 서버
├── setup.py            ← 주제 세팅 스크립트
├── requirements.txt    ← 필요한 라이브러리 목록
├── static/
│   └── index.html      ← 브라우저 UI
└── topics/             ← 주제별 템플릿 (setup.py가 여기서 복사)
    ├── 1_qc/
    ├── 2_saas/
    ├── 3_marketing/
    ├── 4_estimate/
    └── 5_material/
```
