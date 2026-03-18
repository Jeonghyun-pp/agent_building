"""
AI Agent Workshop - 나만의 Agent 만들기

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
  📈 주제: 마케팅 성과 분석봇
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

[미션]
  디지털 마케팅 캠페인의 성과를 분석하는 Agent를 만드세요.
  캠페인 데이터를 입력하면 핵심 지표를 계산하고,
  업종별 벤치마크 대비 성과 등급을 매겨야 합니다.

[예시 요청]
  - "이번 달 네이버 검색광고에 200만원 썼고, 클릭 5000번, 전환 120건, 매출 800만원이야. 성과 분석해줘"
  - "인스타 광고 CTR이 1.8%인데 괜찮은 거야?"
  - "광고비 300만원으로 ROAS 400% 달성하려면 매출이 얼마 나와야 해?"
  - "우리 CPA가 15,000원인데 이커머스 평균 대비 어때?"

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
# ┃  이 Agent는 마케팅 성과 분석 전문가입니다.                    ┃
# ┃  시스템 프롬프트에 아래 내용을 포함하면 좋습니다:              ┃
# ┃    - 디지털 마케팅 성과 분석 전문가로서의 역할                ┃
# ┃    - 반드시 search_knowledge로 벤치마크/기준을 먼저 조회하라  ┃
# ┃    - 지표 계산 Tool을 사용하여 정확한 수치를 산출하라         ┃
# ┃    - 벤치마크 대비 등급과 개선 방안을 함께 제시하라           ┃
# ┃    - 한국어로 답변하라                                        ┃
# ┗━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┛

AGENT_NAME = ""  #TODO 1-1: Agent 이름을 지어주세요

SYSTEM_PROMPT = """

"""  #TODO 1-2: 시스템 프롬프트를 작성하세요


# ── KNOWLEDGE BASE (수정하지 마세요) ────────────────────────────

KNOWLEDGE = [
    # ── 지표 정의 ──
    "ROAS (Return On Ad Spend): 광고 수익률. 공식 = 매출 ÷ 광고비 × 100(%). ROAS 300%는 1원 투자에 3원 매출을 의미.",
    "CPA (Cost Per Acquisition): 전환당 비용. 공식 = 광고비 ÷ 전환 수. 전환 1건을 얻는 데 드는 비용.",
    "CVR (Conversion Rate): 전환율. 공식 = 전환 수 ÷ 클릭 수 × 100(%). 클릭 후 실제 구매/가입한 비율.",
    "CTR (Click Through Rate): 클릭률. 공식 = 클릭 수 ÷ 노출 수 × 100(%). 광고를 본 사람 중 클릭한 비율.",
    "CPC (Cost Per Click): 클릭당 비용. 공식 = 광고비 ÷ 클릭 수. 클릭 1회당 지불하는 금액.",
    "CPM (Cost Per Mille): 1000회 노출당 비용. 공식 = 광고비 ÷ 노출 수 × 1000. 브랜드 인지도 캠페인에서 주로 사용.",

    # ── 채널별 벤치마크 (이커머스 업종) ──
    "이커머스 - 네이버 검색광고 벤치마크: CTR 평균 3.5%, CVR 평균 2.8%, CPC 평균 450원, ROAS 평균 350%, CPA 평균 12,000원",
    "이커머스 - 구글 검색광고 벤치마크: CTR 평균 2.8%, CVR 평균 2.3%, CPC 평균 600원, ROAS 평균 300%, CPA 평균 15,000원",
    "이커머스 - 인스타그램 광고 벤치마크: CTR 평균 1.2%, CVR 평균 1.5%, CPC 평균 350원, ROAS 평균 250%, CPA 평균 18,000원",
    "이커머스 - 페이스북 광고 벤치마크: CTR 평균 1.0%, CVR 평균 1.3%, CPC 평균 300원, ROAS 평균 230%, CPA 평균 20,000원",
    "이커머스 - 카카오모먼트 벤치마크: CTR 평균 0.8%, CVR 평균 1.0%, CPC 평균 250원, ROAS 평균 200%, CPA 평균 22,000원",

    # ── 채널별 벤치마크 (SaaS/B2B 업종) ──
    "SaaS/B2B - 네이버 검색광고 벤치마크: CTR 평균 2.5%, CVR 평균 1.5%, CPC 평균 800원, ROAS 평균 500%, CPA 평균 35,000원",
    "SaaS/B2B - 구글 검색광고 벤치마크: CTR 평균 2.2%, CVR 평균 1.8%, CPC 평균 1,200원, ROAS 평균 450%, CPA 평균 40,000원",
    "SaaS/B2B - 링크드인 광고 벤치마크: CTR 평균 0.5%, CVR 평균 2.0%, CPC 평균 3,500원, ROAS 평균 400%, CPA 평균 80,000원",

    # ── 성과 등급 기준 ──
    "ROAS 등급 기준: 500% 이상 → S등급(탁월), 400~499% → A등급(우수), 300~399% → B등급(양호), 200~299% → C등급(보통), 200% 미만 → D등급(개선필요)",
    "CVR 등급 기준: 벤치마크 대비 150% 이상 → S등급, 120~149% → A등급, 80~119% → B등급(평균), 50~79% → C등급, 50% 미만 → D등급",
    "CTR 등급 기준: 벤치마크 대비 150% 이상 → S등급, 120~149% → A등급, 80~119% → B등급(평균), 50~79% → C등급, 50% 미만 → D등급",

    # ── 개선 가이드 ──
    "CTR이 낮을 때: 광고 소재(이미지/카피) 변경, 타겟 오디언스 재설정, 광고 게재 위치 변경 검토",
    "CVR이 낮을 때: 랜딩페이지 UX 개선, 가격/혜택 재구성, 페이지 로딩 속도 최적화, CTA 버튼 위치 및 문구 변경",
    "CPA가 높을 때: 타겟 범위 축소(고효율 세그먼트 집중), 저효율 키워드/소재 OFF, 리타겟팅 비중 확대",
    "ROAS가 낮을 때: 객단가 높은 상품 중심으로 광고 집중, 번들/업셀 전략 도입, 저효율 채널 예산 재배분",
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
    """Knowledge Base에서 질문과 관련된 정보를 검색합니다. 지표 정의, 벤치마크, 등급 기준, 개선 가이드를 찾을 때 사용하세요."""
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
# ┃  #TODO 2 — 마케팅 지표 계산 Tool을 만드세요                    ┃
# ┃                                                             ┃
# ┃  search_knowledge(RAG 검색)는 이미 만들어져 있습니다.         ┃
# ┃  여기서는 "캠페인 데이터로 핵심 지표를 계산하는 Tool"을       ┃
# ┃  만들어야 합니다.                                             ┃
# ┃                                                             ┃
# ┃  💡 힌트:                                                    ┃
# ┃    - ROAS = 매출(revenue) ÷ 광고비(spend) × 100             ┃
# ┃    - CPA = 광고비(spend) ÷ 전환 수(conversions)             ┃
# ┃    - CVR = 전환 수(conversions) ÷ 클릭 수(clicks) × 100     ┃
# ┃    - CPC = 광고비(spend) ÷ 클릭 수(clicks)                  ┃
# ┃                                                             ┃
# ┃  📌 파라미터를 정확히 정의하는 게 핵심입니다!                 ┃
# ┃    - 4개 파라미터가 모두 있어야 모든 지표 산출 가능           ┃
# ┃    - spend 없으면 → ROAS, CPA, CPC 모두 계산 불가           ┃
# ┃    - clicks 없으면 → CVR, CPC 계산 불가                     ┃
# ┗━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┛

@tool
def calculate_metrics(spend: float, revenue: float, clicks: int, conversions: int) -> str:  #TODO 2: 이 Tool을 완성하세요
    """캠페인 데이터(광고비, 매출, 클릭수, 전환수)를 기반으로 마케팅 핵심 지표를 계산합니다."""
    # 여기에 지표 계산 로직을 작성하세요
    # 1. ROAS, CPA, CVR, CPC 각각 계산
    # 2. 결과를 보기 좋게 정리해서 반환
    # 3. (선택) 0으로 나누는 경우 예외 처리
    return "지표 계산 로직을 구현하세요"


tools = [search_knowledge, calculate_metrics]  #TODO 2: Tool을 추가로 만들었다면 이 리스트에 등록하세요


# ┏━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┓
# ┃  #TODO 3 — Agent에게 작업을 지시하세요                        ┃
# ┃                                                             ┃
# ┃  예시:                                                       ┃
# ┃    "네이버 검색광고 200만원, 클릭 5000, 전환 120, 매출 800만  ┃
# ┃     성과 분석해줘"                                            ┃
# ┗━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┛

USER_REQUEST = ""  #TODO 3: Agent에게 보낼 요청을 작성하세요
