# AI Agent Workshop — 나만의 Agent 만들기

## 개요

LLM 기반 AI Agent의 핵심 구조를 이해하고, 직접 Agent를 설계·구현하는 실습입니다.
**System Prompt, Tool, RAG(Knowledge Base)** 를 직접 다루며,
Agent가 어떻게 판단하고 행동하는지를 브라우저 UI에서 실시간으로 확인합니다.

산학협력 전, 코드보다는 산업의 엄밀한 부분을 정의하고, 검증해보기 위한 실습입니다!

---

## 실습 흐름

```
1단계  팀별 주제 배정 & 기획 
       └ 주제 파악 → 미션 확인 → Tool 설계 토론

2단계  구현 
       └ agent.py 의 TODO 3개를 채워서 Agent 완성

3단계  실행 & 확인 
       └ 브라우저에서 Agent 실행 → 로그로 동작 원리 확인
```

---

## 환경 세팅

```bash
pip install -r requirements.txt
```

> **API 키**: `agent.py` 상단의 `OPENAI_API_KEY`는 강사가 사전에 세팅합니다.
> 직접 수정하지 마세요.

팀 주제에 맞는 파일을 세팅합니다.

```bash
python setup.py [번호]
```

| 팀 | 주제 | 명령어 |
|----|------|--------|
| 1 | 품질관리(QC) 봇 | `python setup.py 1` |
| 2 | SaaS 요금 상담봇 | `python setup.py 2` |
| 3 | 마케팅 성과 분석봇 | `python setup.py 3` |
| 4 | 견적 산출봇 | `python setup.py 4` |
| 5 | 건축 자재 계산봇 | `python setup.py 5` |

실행:

```bash
python run.py
# 브라우저에서 http://localhost:8000 접속
```

---

## 주제별 미션

### 1. 🏭 품질관리(QC) 봇

> 측정값을 입력하면 합격/불합격을 판정하고, 불합격 시 원인과 조치를 안내하라

- Knowledge: 제품 4종의 규격·공차, 불량 유형 6종, 공정능력 기준
- 만들 Tool (3개):

| Tool | 파라미터 | 역할 |
|------|---------|------|
| `judge_quality` | `product, spec_type, measurement` | 측정값 합격/불합격 판정 |
| `calculate_cpk` | `mean, std_dev, usl, lsl` | 공정능력지수(Cpk) 계산 |
| `calculate_defect_rate` | `total, defects` | 불량률 계산 + 등급 판정 |

- 핵심: `judge_quality`에서 `spec_type`이 빠지면 "길이"인지 "외경"인지 구분 불가 → 판정 실패

**예시 요청**
```
A-100 볼트의 길이를 쟀더니 10.08mm가 나왔어. 합격이야?
B-200 너트의 내경 불량이 자꾸 나와. 원인이 뭘까?
이번 달 A-100 생산 1000개 중 불량 23개, 불량률 분석해줘
```

---

### 2. 💰 SaaS 요금 상담봇

> 고객 조건을 듣고 최적 플랜을 추천하고 정확한 비용을 산출하라

- Knowledge: 4개 플랜, 할인 정책 4종, 애드온 4종, 결제·환불 정책
- 만들 Tool (3개):

| Tool | 파라미터 | 역할 |
|------|---------|------|
| `calculate_cost` | `plan, users, months, annual` | 할인 적용 비용 계산 |
| `recommend_plan` | `required_feature, users` | 조건 기반 최적 플랜 추천 |
| `calculate_addon` | `addon_name, plan, users` | 애드온 추가 비용 계산 |

- 핵심: `calculate_cost`에서 `annual` 빠지면 연간결제 할인 적용 여부를 모름 → 금액 오류

**예시 요청**
```
우리 팀 25명인데 간트차트 필요하고 보안 팩도 추가하고 싶어. 연간결제 총 비용?
Pro 플랜 40명, 연간결제하면 할인 얼마나 돼?
월 예산 50만원인데 최대 몇 명까지 쓸 수 있어?
```

---

### 3. 📈 마케팅 성과 분석봇

> 캠페인 데이터를 입력하면 핵심 지표를 계산하고, 벤치마크 대비 등급을 매겨라

- Knowledge: 지표 정의 6종, 채널별 벤치마크 8개, 등급 기준, 개선 가이드
- 만들 Tool (3개):

| Tool | 파라미터 | 역할 |
|------|---------|------|
| `calculate_metrics` | `spend, revenue, clicks, conversions` | ROAS/CPA/CVR/CPC 산출 |
| `grade_performance` | `metric_name, metric_value, benchmark_value` | 벤치마크 대비 등급 판정 |
| `simulate_target` | `target_metric, target_value, spend, clicks` | 목표 달성 역계산 |

- 핵심: `calculate_metrics`에 4개 파라미터 모두 필요. 하나라도 빠지면 지표 산출 불가

**예시 요청**
```
네이버 검색광고에 200만원 썼고, 클릭 5000번, 전환 120건, 매출 800만원. 성과 분석해줘
인스타 광고 CTR이 1.8%인데 이커머스 평균 대비 어때?
광고비 300만원으로 ROAS 400% 달성하려면 매출이 얼마 나와야 해?
```

---

### 4. 🏗️ 견적 산출봇

> 자재와 수량을 입력하면 할인·부가세 포함 총 견적가를 산출하라

- Knowledge: 바닥재 5종, 벽재 6종, 타일 3종, 도장 2종, 할인 정책
- 만들 Tool (3개):

| Tool | 파라미터 | 역할 |
|------|---------|------|
| `calculate_item` | `material_name, unit_price, labor_price, quantity` | 단일 항목 자재비+공임비 |
| `apply_discount` | `total_material_cost` | 자재비 기준 할인 금액 계산 |
| `summarize_quote` | `total_material_cost, total_labor_cost, discount_amount` | 최종 합산+부가세+총액 |

- 핵심: 할인은 자재비에만 적용, 공임비는 할인 미적용. 부가세는 할인 후 금액에 10%

**예시 요청**
```
거실 원목마루 30평이랑 욕실 벽타일 15㎡ 시공 견적 내줘
합판 50장이랑 석고보드 80장 필요한데 총 얼마야?
총 예산 500만원인데 원목마루 몇 평까지 가능해?
```

---

### 5. 📐 건축 자재 계산봇

> 시공 면적과 자재 종류를 입력하면 필요 수량(손실분 포함)과 비용을 산출하라

- Knowledge: 벽돌 4종, 콘크리트 3종, 지붕재 3종, 단열재 4종, 목재 3종, 철근 3종
- 만들 Tool (3개):

| Tool | 파라미터 | 역할 |
|------|---------|------|
| `calculate_material` | `area_m2, unit_per_m2, unit_price, loss_rate` | 면적 기반 수량+비용 |
| `calculate_volume` | `length_m, width_m, thickness_m, unit_price_per_m3, loss_rate` | 체적 기반 계산 (콘크리트) |
| `convert_unit` | `value, from_unit, to_unit` | 단위 변환 (평↔㎡, ㎥↔대) |

- 핵심: `loss_rate`(할증률) 빠뜨리면 현장에서 자재 부족. 자재는 올림 처리 필수

**예시 요청**
```
벽면 45㎡에 시멘트벽돌 몇 장 필요해?
콘크리트 타설, 가로 10m × 세로 8m × 두께 15cm, 레미콘 몇 대야?
외벽 단열재 100㎡, 압출법이랑 비드법 비용 비교해줘
```

---

## Tool 정의가 엄밀해야 하는 이유

Agent는 Tool의 **파라미터 이름, 타입, docstring**만 보고 사용법을 판단합니다.
정의가 부실하면 Agent가 Tool을 제대로 사용하지 못하고 무한 루프에 빠집니다.

| | 엄밀한 정의 | 부실한 정의 |
|---|---|---|
| 파라미터 | `product: str, spec_type: str, measurement: float` | `product: str, measurement: float` (spec_type 누락) |
| docstring | "측정값을 규격과 비교하여 합격/불합격을 판정합니다" | "제품을 검사합니다" |
| 결과 | Agent가 정확한 파라미터를 넘겨서 판정 성공 | Agent가 "A-100 볼트"를 넘기지만 코드는 "A-100"만 인식 → 실패 → 재시도 → 또 실패 → 무한 루프 |

**핵심**: Tool은 LLM과 코드 사이의 계약서입니다. 계약이 모호하면 소통이 안 됩니다.

---

## 채울 곳 (TODO 3개)

`agent.py`와 `tools.py` 에서 `#TODO`를 검색하면 수정할 곳 3군데가 나옵니다.

### TODO 1 — Agent 이름 + 시스템 프롬프트

```python
AGENT_NAME = ""           # Agent 이름
SYSTEM_PROMPT = """..."""  # Agent의 역할, 행동 방식, 답변 스타일
```

좋은 시스템 프롬프트란?
- Agent의 전문 분야를 명확히 정의
- **반드시 Tool을 사용하라**고 지시 (이게 없으면 Agent가 도구 없이 대답함)
- 답변 스타일/언어를 지정

### TODO 2 — Tool 구현

```python
@tool
def my_tool(param1: str, param2: float) -> str:
    """이 도구의 설명. LLM이 이 설명을 읽고 사용 여부를 결정합니다."""
    # 계산 로직
    return "결과"
```

Tool 만드는 법:
1. `@tool` 데코레이터를 붙인다
2. `"""docstring"""` 을 **반드시** 작성한다 (LLM이 읽는 설명서)
3. **파라미터 이름과 타입**을 정확히 정의한다
4. 계산 로직을 구현한다

### TODO 3 — 요청 작성

```python
USER_REQUEST = "Agent에게 보낼 첫 번째 요청"
```

브라우저 UI에서 다른 요청으로 변경할 수도 있습니다.

---

## Agent 작동 원리

UI에서 실행하면 아래 루프가 실시간 로그로 표시됩니다.

```
👤 User    → 사용자 요청
🧠 Think   → LLM이 상황 분석, 어떤 Tool을 쓸지 판단
⚡ Act     → Tool 호출 (함수명 + 파라미터 표시)
👁️ Observe → Tool 반환값 확인
   ↑ 목표 미달성 시 Think으로 복귀 (반복)
💬 Answer  → 최종 답변 생성
```

왼쪽 패널에서 System Prompt, Knowledge Base, 등록된 Tools를 확인할 수 있습니다.

---

## 파일 구조

```
workshop-agent/
├── agent.py            ← TODO 1, 3: Agent 이름/프롬프트/요청
├── tools.py            ← TODO 2: Tool 함수 구현
├── knowledge.py        ← Knowledge Base 데이터 (수정 불필요)
├── config.py           ← API 설정 (수정 불필요)
├── rag.py              ← RAG 검색 엔진 (수정 불필요)
├── run.py              ← 서버 (수정 불필요)
├── setup.py            ← 주제 세팅 스크립트
├── requirements.txt
├── static/
│   └── index.html      ← 브라우저 UI (수정 불필요)
└── topics/
    ├── 1_qc/           ← 품질관리 봇
    ├── 2_saas/         ← SaaS 요금 상담봇
    ├── 3_marketing/    ← 마케팅 성과 분석봇
    ├── 4_estimate/     ← 견적 산출봇
    └── 5_material/     ← 건축 자재 계산봇
```
