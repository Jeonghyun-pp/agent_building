"""
AI Agent Workshop - 나만의 Agent 만들기

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
  🏗️ 주제: 견적 산출봇
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

[미션]
  인테리어 시공 업체의 견적 산출 Agent를 만드세요.
  고객이 원하는 자재와 수량을 입력하면
  항목별 소계, 할인, 부가세를 포함한 총 견적가를 산출해야 합니다.

[예시 요청]
  - "거실 바닥에 원목마루 30평 시공하려는데 견적 내줘"
  - "합판 50장이랑 석고보드 80장 필요한데 총 얼마야?"
  - "욕실 타일 시공, 벽 15㎡ + 바닥 8㎡, 할인 가능해?"
  - "총 예산 500만원인데 원목마루 몇 평까지 가능해?"

[수정할 곳: #TODO 를 검색하세요 (3군데)]
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
"""

import os
from langchain_core.tools import tool
from openai import OpenAI
import requests

# 설정 (강사가 사전에 세팅 - 수정하지 마세요)
os.environ["OPENROUTER_API_KEY"] = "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"
OPENROUTER_BASE_URL = "https://openrouter.ai/api/v1"
MODEL = "google/gemini-2.0-flash-001"


# ┏━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┓
# ┃  #TODO 1 — Agent의 이름과 역할을 정의하세요                    ┃
# ┃                                                             ┃
# ┃  이 Agent는 인테리어 견적 전문가입니다.                       ┃
# ┃  시스템 프롬프트에 아래 내용을 포함하면 좋습니다:              ┃
# ┃    - 인테리어 견적 산출 전문가로서의 역할                     ┃
# ┃    - 반드시 search_knowledge로 자재 단가/정보를 먼저 조회하라 ┃
# ┃    - 견적 계산 Tool을 사용하여 정확한 금액을 산출하라         ┃
# ┃    - 할인과 부가세를 반드시 포함하라                          ┃
# ┃    - 한국어로 답변하라                                        ┃
# ┗━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┛

AGENT_NAME = ""  #TODO 1-1: Agent 이름을 지어주세요

SYSTEM_PROMPT = """

"""  #TODO 1-2: 시스템 프롬프트를 작성하세요


# ── KNOWLEDGE BASE (수정하지 마세요) ────────────────────────────

KNOWLEDGE = [
    # ── 바닥재 ──
    "원목마루: 자재 단가 85,000원/㎡, 공임비 25,000원/㎡, 단위 ㎡. 시공 시 할증률 10% 권장. 1평 = 3.3㎡.",
    "강화마루: 자재 단가 35,000원/㎡, 공임비 15,000원/㎡, 단위 ㎡. 시공 시 할증률 8% 권장. 1평 = 3.3㎡.",
    "강마루: 자재 단가 55,000원/㎡, 공임비 20,000원/㎡, 단위 ㎡. 시공 시 할증률 8% 권장. 1평 = 3.3㎡.",
    "데코타일: 자재 단가 18,000원/㎡, 공임비 12,000원/㎡, 단위 ㎡. 시공 시 할증률 5% 권장.",
    "폴리싱타일(600×600): 자재 단가 25,000원/㎡, 공임비 30,000원/㎡, 단위 ㎡. 시공 시 할증률 10% 권장.",

    # ── 벽재 ──
    "석고보드(9.5mm): 자재 단가 4,500원/장, 규격 900×1800mm(1.62㎡/장), 공임비 8,000원/장.",
    "석고보드(12.5mm): 자재 단가 5,800원/장, 규격 900×1800mm(1.62㎡/장), 공임비 8,000원/장.",
    "합판(12mm): 자재 단가 15,000원/장, 규격 1220×2440mm(2.98㎡/장), 공임비 10,000원/장.",
    "합판(18mm): 자재 단가 22,000원/장, 규격 1220×2440mm(2.98㎡/장), 공임비 12,000원/장.",
    "실크벽지: 자재 단가 8,000원/롤, 1롤 시공면적 약 5㎡, 공임비 6,000원/롤. 풀 포함.",
    "합지벽지: 자재 단가 4,500원/롤, 1롤 시공면적 약 5㎡, 공임비 5,000원/롤. 풀 포함.",

    # ── 타일 ──
    "욕실 벽타일(300×600): 자재 단가 22,000원/㎡, 공임비 35,000원/㎡, 단위 ㎡. 할증률 12% 권장(절단 손실).",
    "욕실 바닥타일(300×300): 자재 단가 18,000원/㎡, 공임비 30,000원/㎡, 단위 ㎡. 할증률 10% 권장.",
    "주방 벽타일(서브웨이): 자재 단가 28,000원/㎡, 공임비 40,000원/㎡, 단위 ㎡. 할증률 15% 권장(절단 많음).",

    # ── 도장 ──
    "벽면 페인트(친환경): 자재 단가 3,500원/㎡, 공임비 5,000원/㎡. 2회 도장 기준. 1L당 약 6㎡ 시공 가능.",
    "천장 페인트: 자재 단가 3,000원/㎡, 공임비 6,000원/㎡. 2회 도장 기준. 높이 추가 시 공임비 20% 할증.",

    # ── 할인 정책 ──
    "할인 기준: 총 자재비(공임비 제외) 기준. 300만원 이상 3% 할인, 500만원 이상 5% 할인, 1000만원 이상 8% 할인.",
    "할인 적용 방식: 자재비에만 할인 적용, 공임비는 할인 미적용. 부가세(10%)는 할인 적용 후 금액에 부과.",

    # ── 기타 ──
    "부가세: 총액(자재비 + 공임비 - 할인금액)의 10%. 견적서에 별도 표기.",
    "운반비: 자재 총 주문금액 100만원 미만 시 운반비 50,000원 별도. 100만원 이상 무료 배송.",
    "견적 유효기간: 발행일로부터 30일. 자재 시세 변동 시 재견적 필요.",
]


# ╔═══════════════════════════════════════════════════════════════╗
# ║  🔍 RAG 검색 엔진 (수정하지 마세요)                              ║
# ╚═══════════════════════════════════════════════════════════════╝

_client = OpenAI(
    base_url=OPENROUTER_BASE_URL,
    api_key=os.environ["OPENROUTER_API_KEY"],
)

def _get_embedding(text: str) -> list[float]:
    resp = _client.embeddings.create(input=text, model="openai/text-embedding-3-small")
    return resp.data[0].embedding

def _cosine_similarity(a: list[float], b: list[float]) -> float:
    dot = sum(x * y for x, y in zip(a, b))
    norm_a = sum(x ** 2 for x in a) ** 0.5
    norm_b = sum(x ** 2 for x in b) ** 0.5
    if norm_a == 0 or norm_b == 0:
        return 0.0
    return dot / (norm_a * norm_b)

_embedding_cache: dict[str, list[float]] = {}

def _get_or_cache_embeddings(knowledge: list[str]) -> list[tuple[str, list[float]]]:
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
    """Knowledge Base에서 질문과 관련된 정보를 검색합니다. 자재 단가, 공임비, 할인 정책 등을 찾을 때 사용하세요."""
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
# ┃  #TODO 2 — 견적 계산 Tool을 만드세요                           ┃
# ┃                                                             ┃
# ┃  search_knowledge(RAG 검색)는 이미 만들어져 있습니다.         ┃
# ┃  여기서는 "자재/수량/할인율로 총 견적가를 계산하는 Tool"을    ┃
# ┃  만들어야 합니다.                                             ┃
# ┃                                                             ┃
# ┃  💡 힌트:                                                    ┃
# ┃    - 자재비 = 자재단가 × 수량                                ┃
# ┃    - 공임비 = 공임단가 × 수량                                ┃
# ┃    - 할인 = 자재비에만 적용 (공임비 할인 없음)               ┃
# ┃    - 부가세 = (자재비 + 공임비 - 할인) × 10%                 ┃
# ┃    - 총액 = 자재비 + 공임비 - 할인 + 부가세                  ┃
# ┃                                                             ┃
# ┃  📌 파라미터를 정확히 정의하는 게 핵심입니다!                 ┃
# ┃    - unit_price(자재단가)와 labor_price(공임비)가 모두 필요   ┃
# ┃    - quantity(수량) 없으면 계산 불가                          ┃
# ┃    - discount_rate 기본값은 0? 아니면 필수?                   ┃
# ┗━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┛

@tool
def calculate_estimate(unit_price: int, labor_price: int, quantity: float, discount_rate: float) -> str:  #TODO 2: 이 Tool을 완성하세요
    """자재 단가, 공임비, 수량, 할인율을 기반으로 견적가를 산출합니다."""
    # 여기에 견적 계산 로직을 작성하세요
    # 1. 자재비 = unit_price × quantity
    # 2. 공임비 = labor_price × quantity
    # 3. 할인액 = 자재비 × discount_rate
    # 4. 부가세 = (자재비 + 공임비 - 할인액) × 0.1
    # 5. 총액 = 자재비 + 공임비 - 할인액 + 부가세
    return "견적 계산 로직을 구현하세요"


tools = [search_knowledge, calculate_estimate]  #TODO 2: Tool을 추가로 만들었다면 이 리스트에 등록하세요


# ┏━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┓
# ┃  #TODO 3 — Agent에게 작업을 지시하세요                        ┃
# ┃                                                             ┃
# ┃  예시:                                                       ┃
# ┃    "거실 원목마루 30평 시공 견적 내줘"                        ┃
# ┃    "합판 50장 + 석고보드 80장 총 비용 알려줘"                ┃
# ┗━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┛

USER_REQUEST = ""  #TODO 3: Agent에게 보낼 요청을 작성하세요
