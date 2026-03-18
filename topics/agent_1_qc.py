"""
AI Agent Workshop - 나만의 Agent 만들기

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
  🏭 주제: 품질관리(QC) 봇
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

[미션]
  전자부품 제조 공장의 품질관리 담당자를 도와주는 Agent를 만드세요.
  측정값을 입력하면 합격/불합격을 판정하고,
  불합격 시 원인 분석과 조치 방안을 안내해야 합니다.

[예시 요청]
  - "A-100 볼트의 길이를 쟀더니 10.08mm가 나왔어. 합격이야?"
  - "B-200 너트의 내경 불량이 자꾸 나오는데 원인이 뭘까?"
  - "C-300 와셔 경도 측정값 58 HRC, 판정해줘"
  - "이번 달 A-100 생산 1000개 중 불량 23개, 공정능력 괜찮은 거야?"

[수정할 곳: #TODO 를 검색하세요 (3군데)]
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
"""

import os
from langchain_core.tools import tool
from openai import OpenAI
import requests

# 설정 (강사가 사전에 세팅 - 수정하지 마세요)
os.environ["OPENROUTER_API_KEY"] = "your-openrouter-api-key-here"
OPENROUTER_BASE_URL = "https://openrouter.ai/api/v1"
MODEL = "openai/gpt-4o-mini"


# ┏━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┓
# ┃  #TODO 1 — Agent의 이름과 역할을 정의하세요                    ┃
# ┃                                                             ┃
# ┃  이 Agent는 품질관리 전문가입니다.                             ┃
# ┃  시스템 프롬프트에 아래 내용을 포함하면 좋습니다:              ┃
# ┃    - 품질관리 전문가로서의 역할                               ┃
# ┃    - 반드시 search_knowledge로 제품 규격을 먼저 조회하라       ┃
# ┃    - 판정 Tool을 사용하여 정확한 합격/불합격을 내라            ┃
# ┃    - 불합격 시 원인과 조치를 함께 안내하라                     ┃
# ┃    - 한국어로 답변하라                                        ┃
# ┗━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┛

AGENT_NAME = ""  #TODO 1-1: Agent 이름을 지어주세요

SYSTEM_PROMPT = """

"""  #TODO 1-2: 시스템 프롬프트를 작성하세요


# ── KNOWLEDGE BASE (수정하지 마세요) ────────────────────────────

KNOWLEDGE = [
    # ── 제품 사양 (규격/공차) ──
    "A-100 육각볼트: 길이 규격 10.00mm, 허용 공차 ±0.05mm, 측정 도구 마이크로미터, 검사 주기 매 100개",
    "A-100 육각볼트: 외경 규격 5.00mm, 허용 공차 ±0.03mm, 측정 도구 마이크로미터",
    "A-100 육각볼트: 인장강도 규격 800MPa 이상, 측정 도구 만능시험기, 샘플 검사 주기 매 500개",
    "B-200 육각너트: 내경 규격 5.05mm, 허용 공차 ±0.04mm, 측정 도구 플러그 게이지",
    "B-200 육각너트: 높이 규격 4.00mm, 허용 공차 ±0.06mm, 측정 도구 하이트 게이지",
    "B-200 육각너트: 경도 규격 HRC 30~38, 측정 도구 로크웰 경도계",
    "C-300 평와셔: 두께 규격 1.50mm, 허용 공차 ±0.08mm, 측정 도구 마이크로미터",
    "C-300 평와셔: 외경 규격 10.00mm, 허용 공차 ±0.10mm, 측정 도구 버니어캘리퍼스",
    "C-300 평와셔: 경도 규격 HRC 55~62, 측정 도구 로크웰 경도계",
    "D-400 스프링핀: 길이 규격 20.00mm, 허용 공차 ±0.10mm, 측정 도구 버니어캘리퍼스",
    "D-400 스프링핀: 외경 규격 3.00mm, 허용 공차 ±0.02mm, 측정 도구 마이크로미터",
    "D-400 스프링핀: 탄성력 규격 50N ±5N, 측정 도구 스프링 시험기",

    # ── 불량 유형별 원인과 조치 ──
    "불량유형 - 치수과대: 주요 원인은 금형 마모 또는 가공 온도 과열. 조치: 금형 교체 주기 확인, 냉각 시스템 점검",
    "불량유형 - 치수과소: 주요 원인은 원자재 수축률 과다 또는 프레스 압력 부족. 조치: 원자재 LOT 교체, 프레스 압력 재설정",
    "불량유형 - 경도과대: 주요 원인은 열처리 온도 과다 또는 유지 시간 초과. 조치: 열처리 온도 프로파일 재설정",
    "불량유형 - 경도부족: 주요 원인은 열처리 온도 미달 또는 담금질 매체 오염. 조치: 열처리로 온도 센서 교정, 담금질유 교체",
    "불량유형 - 표면 크랙: 주요 원인은 급속 냉각 또는 원자재 내부 결함. 조치: 냉각 속도 조절, 원자재 수입검사 강화",
    "불량유형 - 버(burr): 주요 원인은 금형 간극 과대 또는 펀치 마모. 조치: 금형 간극 재조정, 펀치 연마 또는 교체",

    # ── 공정능력 기준 ──
    "공정능력지수(Cpk) 판정 기준: Cpk >= 1.67 → A등급(우수), 1.33 <= Cpk < 1.67 → B등급(양호), 1.00 <= Cpk < 1.33 → C등급(보통, 개선필요), Cpk < 1.00 → D등급(불량, 즉시개선)",
    "공정능력지수(Cpk) 계산법: Cpk = min((USL - 평균) / (3 × 표준편차), (평균 - LSL) / (3 × 표준편차)). USL=상한규격, LSL=하한규격",
    "불량률 관리 기준: 불량률 0.5% 이하 → 정상, 0.5~1.0% → 주의, 1.0~2.0% → 경고(원인분석 필요), 2.0% 초과 → 라인 중단 검토",
]


# ╔═══════════════════════════════════════════════════════════════╗
# ║  🔍 RAG 검색 엔진 (수정하지 마세요)                            ║
# ║                                                               ║
# ║  위의 KNOWLEDGE 데이터를 임베딩(벡터)으로 변환한 뒤,            ║
# ║  질문과 가장 유사한 항목을 찾아 반환합니다.                     ║
# ║                                                               ║
# ║  작동 원리:                                                    ║
# ║    1. 텍스트 → 숫자 벡터로 변환 (임베딩)                       ║
# ║    2. 질문도 같은 방식으로 벡터 변환                            ║
# ║    3. 두 벡터의 유사도(코사인)를 계산                           ║
# ║    4. 가장 유사한 상위 3개를 반환                               ║
# ╚═══════════════════════════════════════════════════════════════╝

_client = OpenAI(
    base_url=OPENROUTER_BASE_URL,
    api_key=os.environ["OPENROUTER_API_KEY"],
)

def _get_embedding(text: str) -> list[float]:
    """텍스트를 벡터(숫자 배열)로 변환합니다."""
    resp = _client.embeddings.create(input=text, model="openai/text-embedding-3-small")
    return resp.data[0].embedding

def _cosine_similarity(a: list[float], b: list[float]) -> float:
    """두 벡터 간의 코사인 유사도를 계산합니다. (1에 가까울수록 유사)"""
    dot = sum(x * y for x, y in zip(a, b))
    norm_a = sum(x ** 2 for x in a) ** 0.5
    norm_b = sum(x ** 2 for x in b) ** 0.5
    if norm_a == 0 or norm_b == 0:
        return 0.0
    return dot / (norm_a * norm_b)

_embedding_cache: dict[str, list[float]] = {}

def _get_or_cache_embeddings(knowledge: list[str]) -> list[tuple[str, list[float]]]:
    """KNOWLEDGE를 임베딩합니다. 이미 캐시된 항목은 건너뜁니다."""
    result = []
    new_texts = [t for t in knowledge if t not in _embedding_cache]
    if new_texts:
        print(f"  📚 Knowledge Base 임베딩 중... ({len(new_texts)}개 신규)")
        for text in new_texts:
            _embedding_cache[text] = _get_embedding(text)
        print(f"  ✅ 임베딩 완료 (총 캐시: {len(_embedding_cache)}개)")
    for text in knowledge:
        result.append((text, _embedding_cache[text]))
    return result

@tool
def search_knowledge(query: str) -> str:
    """Knowledge Base에서 질문과 관련된 정보를 검색합니다. 제품 규격, 불량 원인, 공정능력 기준 등을 찾을 때 사용하세요."""
    if not KNOWLEDGE:
        return "Knowledge Base가 비어 있습니다."
    knowledge_embeddings = _get_or_cache_embeddings(KNOWLEDGE)
    query_emb = _get_embedding(query)
    scored = [
        (text, _cosine_similarity(query_emb, emb))
        for text, emb in knowledge_embeddings
    ]
    scored.sort(key=lambda x: x[1], reverse=True)
    top = scored[:3]
    results = "\n".join(f"- {text} (유사도: {score:.2f})" for text, score in top)
    return f"검색 결과 (상위 {len(top)}건):\n{results}"


# ┏━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┓
# ┃  #TODO 2 — 품질 판정 Tool을 만드세요                           ┃
# ┃                                                             ┃
# ┃  search_knowledge(RAG 검색)는 이미 만들어져 있습니다.         ┃
# ┃  여기서는 "측정값을 받아 합격/불합격을 판정하는 Tool"을        ┃
# ┃  만들어야 합니다.                                             ┃
# ┃                                                             ┃
# ┃  💡 힌트:                                                    ┃
# ┃    - 어떤 제품(product)의 어떤 항목(spec_type)인지 알아야     ┃
# ┃      규격과 공차를 찾을 수 있습니다                           ┃
# ┃    - 측정값(measurement)이 규격 ± 공차 범위 안인지 비교       ┃
# ┃    - 범위 밖이면 "치수과대" 또는 "치수과소"로 분류            ┃
# ┃                                                             ┃
# ┃  📌 파라미터를 정확히 정의하는 게 핵심입니다!                 ┃
# ┃    - product만 있으면? → 어떤 항목을 판정할지 모름            ┃
# ┃    - measurement만 있으면? → 어떤 기준으로 비교할지 모름      ┃
# ┃    - 세 가지가 모두 있어야 판정이 가능합니다                  ┃
# ┗━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┛

@tool
def judge_quality(product: str, spec_type: str, measurement: float) -> str:  #TODO 2: 이 Tool을 완성하세요
    """측정값을 규격과 비교하여 합격/불합격을 판정합니다."""
    # 여기에 판정 로직을 작성하세요
    # 1. product와 spec_type으로 규격/공차를 찾고
    # 2. measurement가 규격 ± 공차 범위 안인지 비교
    # 3. 합격/불합격 + 편차를 반환
    return "판정 로직을 구현하세요"


tools = [search_knowledge, judge_quality]  #TODO 2: Tool을 추가로 만들었다면 이 리스트에 등록하세요


# ┏━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┓
# ┃  #TODO 3 — Agent에게 작업을 지시하세요                        ┃
# ┃                                                             ┃
# ┃  예시:                                                       ┃
# ┃    "A-100 볼트 길이 10.08mm, 합격인지 판정해줘"              ┃
# ┃    "B-200 너트 내경 불량 원인이 뭘까?"                       ┃
# ┗━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┛

USER_REQUEST = ""  #TODO 3: Agent에게 보낼 요청을 작성하세요
