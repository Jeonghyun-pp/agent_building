"""
AI Agent Workshop - 나만의 Agent 만들기

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
  📐 주제: 건축 자재 계산봇
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

[미션]
  건축 현장의 자재 수량 산출 Agent를 만드세요.
  시공 면적과 자재 종류를 입력하면
  필요 수량(손실분 포함)과 예상 비용을 정확히 산출해야 합니다.

[예시 요청]
  - "벽면 45㎡에 시멘트벽돌 쌓으려면 벽돌 몇 장 필요해?"
  - "지붕 120㎡에 아스팔트 싱글 시공, 할증 포함 수량이랑 비용 알려줘"
  - "콘크리트 타설, 가로 10m × 세로 8m × 두께 15cm, 레미콘 몇 대 불러야 해?"
  - "외벽 단열재 100㎡ 시공인데 압출법이랑 비드법 비용 비교해줘"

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
# ┃  이 Agent는 건축 자재 수량 산출 전문가입니다.                  ┃
# ┃  시스템 프롬프트에 아래 내용을 포함하면 좋습니다:              ┃
# ┃    - 건축 자재 수량 산출 전문가로서의 역할                    ┃
# ┃    - 반드시 search_knowledge로 자재 스펙을 먼저 조회하라      ┃
# ┃    - 수량 계산 Tool을 사용하여 정확한 수량을 산출하라         ┃
# ┃    - 할증률(손실분)을 반드시 포함하라                         ┃
# ┃    - 단위 변환(평↔㎡, ㎥↔대 등)을 정확히 하라               ┃
# ┃    - 한국어로 답변하라                                        ┃
# ┗━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┛

AGENT_NAME = ""  #TODO 1-1: Agent 이름을 지어주세요

SYSTEM_PROMPT = """

"""  #TODO 1-2: 시스템 프롬프트를 작성하세요


# ── KNOWLEDGE BASE (수정하지 마세요) ────────────────────────────

KNOWLEDGE = [
    # ── 벽돌류 ──
    "시멘트벽돌(190×90×57mm): 1㎡당 약 75장 소요(10mm 줄눈 포함). 단가 220원/장. 권장 할증률 5%. 1팔레트 = 500장.",
    "적벽돌(210×100×60mm): 1㎡당 약 65장 소요(10mm 줄눈 포함). 단가 350원/장. 권장 할증률 5%. 1팔레트 = 400장.",
    "블록(390×190×190mm): 1㎡당 약 13개 소요(10mm 줄눈 포함). 단가 800원/개. 권장 할증률 3%.",
    "인터록킹블록(200×100×60mm): 1㎡당 약 50개 소요. 단가 450원/개. 권장 할증률 8%(절단 손실).",

    # ── 콘크리트/시멘트 ──
    "레미콘(25-210-12): 단가 75,000원/㎥. 1대당 6㎥ 운반. 타설 시 할증률 3~5%. 펌프카 사용 시 별도 비용 300,000원/회.",
    "시멘트(포틀랜드): 40kg/포, 단가 5,500원/포. 모르타르 배합 시 1㎡(두께 10mm)당 약 1.5포 소요.",
    "모래(세척사): 단가 35,000원/㎥. 모르타르 배합 시 시멘트:모래 = 1:3 비율. 1㎥ = 약 1.5톤.",

    # ── 지붕재 ──
    "아스팔트싱글: 1㎡당 자재 단가 12,000원. 시공비 15,000원/㎡. 권장 할증률 10%(겹침+절단). 1묶음 = 3.1㎡ 커버.",
    "칼라강판(골강판): 1㎡당 자재 단가 18,000원. 시공비 12,000원/㎡. 권장 할증률 5%. 규격 폭 720mm.",
    "기와(시멘트기와): 1㎡당 약 16장 소요. 단가 1,800원/장. 시공비 20,000원/㎡. 권장 할증률 7%.",

    # ── 단열재 ──
    "압출법보온판(XPS, 50mm): 1㎡당 자재 단가 8,500원. 규격 600×1200mm(0.72㎡/장). 시공비 6,000원/㎡. 할증률 3%.",
    "비드법보온판(EPS, 50mm): 1㎡당 자재 단가 4,500원. 규격 600×1200mm(0.72㎡/장). 시공비 5,000원/㎡. 할증률 3%.",
    "글라스울(100mm): 1㎡당 자재 단가 6,000원. 규격 600×1200mm(0.72㎡/장). 시공비 5,500원/㎡. 할증률 5%.",
    "우레탄폼(뿜칠, 30mm): 1㎡당 자재+시공 단가 15,000원. 별도 장비 필요. 최소 시공면적 50㎡.",

    # ── 목재 ──
    "각재(40×40mm): 단가 2,500원/m. 1묶음 = 20본(3.6m). 경량 칸막이 프레임: 1㎡당 약 3m 소요.",
    "합판(12mm, 구조용): 단가 18,000원/장. 규격 1220×2440mm(2.98㎡/장). 할증률 10%(절단 손실). 바닥하지: 1㎡당 0.34장.",
    "OSB합판(11mm): 단가 14,000원/장. 규격 1220×2440mm(2.98㎡/장). 할증률 10%. 벽체 하지용.",

    # ── 철근/철물 ──
    "철근(D10, 10mm): 단가 850원/m, 1본 = 8m. 슬래브 배근: 1㎡당 약 12m 소요(200mm 간격, 양방향).",
    "철근(D13, 13mm): 단가 1,400원/m, 1본 = 8m. 기초/보 배근용. 할증률 5%(이음/절단).",
    "와이어메쉬(150×150×5mm): 단가 3,500원/㎡. 규격 1000×2000mm(2㎡/장). 경량 슬래브 보강용. 할증률 10%(겹침).",

    # ── 단위 환산 ──
    "면적 환산: 1평 = 3.3058㎡, 1㎡ = 0.3025평. 예: 30평 = 약 99.17㎡.",
    "체적 환산: 1㎥ = 1000L. 콘크리트 체적 = 가로(m) × 세로(m) × 두께(m).",
]


# ╔═══════════════════════════════════════════════════════════════╗
# ║  🔍 RAG 검색 엔진 (수정하지 마세요)                            ║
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
    """Knowledge Base에서 질문과 관련된 정보를 검색합니다. 자재 스펙, 소요량, 단가, 할증률 등을 찾을 때 사용하세요."""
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
# ┃  #TODO 2 — 자재 수량 계산 Tool을 만드세요                      ┃
# ┃                                                             ┃
# ┃  search_knowledge(RAG 검색)는 이미 만들어져 있습니다.         ┃
# ┃  여기서는 "면적과 자재 스펙으로 필요 수량을 계산하는 Tool"을  ┃
# ┃  만들어야 합니다.                                             ┃
# ┃                                                             ┃
# ┃  💡 힌트:                                                    ┃
# ┃    - 기본 수량 = 면적(area_m2) × 1㎡당 소요량(unit_per_m2)  ┃
# ┃    - 할증 포함 = 기본 수량 × (1 + loss_rate)                 ┃
# ┃    - 비용 = 할증 포함 수량 × 단가(unit_price)               ┃
# ┃                                                             ┃
# ┃  📌 파라미터를 정확히 정의하는 게 핵심입니다!                 ┃
# ┃    - area_m2 없으면 → 수량 계산 불가                         ┃
# ┃    - unit_per_m2 없으면 → 몇 개 필요한지 모름                ┃
# ┃    - loss_rate 빠뜨리면 → 현장에서 자재 부족 발생!           ┃
# ┃    - unit_price 없으면 → 비용 산출 불가                      ┃
# ┗━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┛

@tool
def calculate_material(area_m2: float, unit_per_m2: float, unit_price: float, loss_rate: float) -> str:  #TODO 2: 이 Tool을 완성하세요
    """시공 면적, ㎡당 소요량, 단가, 할증률을 기반으로 필요 자재 수량과 비용을 계산합니다."""
    # 여기에 수량 계산 로직을 작성하세요
    # 1. 기본 수량 = area_m2 × unit_per_m2
    # 2. 할증 포함 수량 = 기본 수량 × (1 + loss_rate)
    # 3. 올림 처리 (자재는 소수점으로 살 수 없으므로)
    # 4. 비용 = 올림 수량 × unit_price
    return "수량 계산 로직을 구현하세요"


tools = [search_knowledge, calculate_material]  #TODO 2: Tool을 추가로 만들었다면 이 리스트에 등록하세요


# ┏━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┓
# ┃  #TODO 3 — Agent에게 작업을 지시하세요                        ┃
# ┃                                                             ┃
# ┃  예시:                                                       ┃
# ┃    "벽면 45㎡에 시멘트벽돌, 수량이랑 비용 알려줘"             ┃
# ┃    "지붕 120㎡ 아스팔트싱글 시공비 계산해줘"                  ┃
# ┗━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┛

USER_REQUEST = ""  #TODO 3: Agent에게 보낼 요청을 작성하세요
