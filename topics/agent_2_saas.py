"""
AI Agent Workshop - 나만의 Agent 만들기

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
  💰 주제: SaaS 요금 상담봇
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

[미션]
  프로젝트 관리 SaaS "TeamFlow"의 요금 상담 Agent를 만드세요.
  고객의 조건(인원, 필요 기능, 예산)을 듣고
  최적 플랜을 추천하고 정확한 비용을 산출해야 합니다.

[예시 요청]
  - "우리 팀 25명인데 간트차트 기능 필요해. 월 얼마야?"
  - "Pro 플랜 40명, 연간결제하면 할인 얼마나 돼?"
  - "월 예산 50만원인데 최대 몇 명까지 쓸 수 있어?"
  - "현재 Starter 쓰고 있는데 Pro로 업그레이드하면 뭐가 달라져?"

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
# ┃  이 Agent는 SaaS 요금 상담 전문가입니다.                      ┃
# ┃  시스템 프롬프트에 아래 내용을 포함하면 좋습니다:              ┃
# ┃    - TeamFlow 요금 상담 전문가로서의 역할                     ┃
# ┃    - 반드시 search_knowledge로 플랜/할인 정보를 먼저 조회하라 ┃
# ┃    - 비용 계산 Tool을 사용하여 정확한 금액을 산출하라         ┃
# ┃    - 고객의 상황에 맞는 최적 플랜을 추천하라                  ┃
# ┃    - 한국어로 친절하게 답변하라                               ┃
# ┗━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┛

AGENT_NAME = ""  #TODO 1-1: Agent 이름을 지어주세요

SYSTEM_PROMPT = """

"""  #TODO 1-2: 시스템 프롬프트를 작성하세요


# ── KNOWLEDGE BASE (수정하지 마세요) ────────────────────────────

KNOWLEDGE = [
    # ── 플랜 기본 정보 ──
    "Free 플랜: 월 0원, 최대 5명, 프로젝트 3개 제한. 기본 칸반보드, 할 일 관리, 팀 채팅 제공. 파일 저장 500MB.",
    "Starter 플랜: 월 인당 8,000원, 최대 20명, 프로젝트 10개 제한. Free 기능 + 타임라인 뷰, 파일 공유(5GB), 이메일 알림.",
    "Pro 플랜: 월 인당 15,000원, 최대 100명, 프로젝트 무제한. Starter 기능 + 간트차트, 워크플로우 자동화, 대시보드, API 연동, 파일 저장 50GB.",
    "Enterprise 플랜: 월 인당 25,000원, 인원 무제한, 프로젝트 무제한. Pro 기능 + SSO(SAML), 감사 로그, 전담 매니저, SLA 99.9%, 파일 저장 무제한, 온프레미스 배포 옵션.",

    # ── 할인 정책 ──
    "연간결제 할인: 모든 유료 플랜 20% 할인 (월 환산 금액 기준). 예: Pro 월 15,000원 → 연간결제 시 월 12,000원.",
    "볼륨 할인 (인원 구간): 1~10명 할인 없음, 11~30명 5% 할인, 31~50명 10% 할인, 51~100명 15% 할인, 100명 초과 별도 협의.",
    "할인 중복 적용: 연간결제 할인과 볼륨 할인은 중복 적용 가능. 적용 순서: 먼저 볼륨 할인 → 그 다음 연간결제 할인.",
    "비영리/교육기관 할인: 별도 신청 시 추가 30% 할인 (연간결제 필수). 볼륨 할인과 중복 적용 불가.",

    # ── 부가 서비스 (애드온) ──
    "애드온 - 고급 보안 팩: 월 인당 3,000원. 2FA 강제, IP 접근 제한, 데이터 암호화 강화. Pro 이상 플랜에서만 가능.",
    "애드온 - 추가 저장 공간: 100GB당 월 20,000원 (팀 단위). 모든 유료 플랜에서 가능.",
    "애드온 - 우선 기술지원: 월 50,000원 (팀 단위). 4시간 내 응답 보장, 화상 지원 포함. Starter 이상 플랜에서 가능.",
    "애드온 - AI 어시스턴트: 월 인당 5,000원. 자동 작업 분배, 일정 최적화, 리스크 예측. Pro 이상 플랜에서만 가능.",

    # ── 결제 및 환불 ──
    "결제 수단: 신용카드(자동결제), 계좌이체(수동), 세금계산서 발행 가능 (Enterprise만 후불 가능).",
    "플랜 변경: 상위 플랜 업그레이드는 즉시 적용, 차액 일할 계산. 하위 플랜 다운그레이드는 다음 결제일부터 적용.",
    "환불 정책: 월간결제는 환불 불가. 연간결제는 결제일로부터 14일 이내 전액 환불, 이후 잔여 기간 일할 환불 (수수료 10%).",
    "무료 체험: Pro 플랜 14일 무료 체험 가능. 체험 종료 후 자동 Free 플랜 전환 (자동 결제 없음).",

    # ── 기능 비교 핵심 ──
    "간트차트: Pro 이상에서만 제공. 프로젝트 일정을 타임라인으로 시각화, 의존성 설정, 크리티컬패스 표시.",
    "워크플로우 자동화: Pro 이상에서만 제공. 조건-행동 기반 자동화 규칙 설정 (예: 상태 변경 시 알림, 자동 담당자 지정).",
    "SSO(SAML): Enterprise에서만 제공. 사내 ID 시스템(Azure AD, Okta 등)과 통합 로그인.",
    "API 연동: Pro 이상에서 제공. REST API, 웹훅 지원. 분당 요청 제한: Pro 60회, Enterprise 600회.",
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
    """Knowledge Base에서 질문과 관련된 정보를 검색합니다. 플랜 정보, 할인 정책, 기능 비교 등을 찾을 때 사용하세요."""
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
# ┃  #TODO 2 — 요금 계산 Tool을 만드세요                           ┃
# ┃                                                             ┃
# ┃  search_knowledge(RAG 검색)는 이미 만들어져 있습니다.         ┃
# ┃  여기서는 "플랜/인원/기간 조건으로 정확한 비용을 계산하는     ┃
# ┃  Tool"을 만들어야 합니다.                                     ┃
# ┃                                                             ┃
# ┃  💡 힌트:                                                    ┃
# ┃    - 플랜(plan)별로 인당 단가가 다름                         ┃
# ┃    - 인원(users) 수에 따라 볼륨 할인율이 달라짐              ┃
# ┃    - 연간결제(annual) 여부에 따라 20% 할인 적용              ┃
# ┃    - 할인 적용 순서: 볼륨 할인 → 연간결제 할인              ┃
# ┃                                                             ┃
# ┃  📌 파라미터를 정확히 정의하는 게 핵심입니다!                 ┃
# ┃    - plan 없으면 → 인당 단가를 알 수 없음                   ┃
# ┃    - users 없으면 → 총액도, 볼륨 할인도 계산 불가            ┃
# ┃    - annual 없으면 → 할인 적용 여부를 모름                   ┃
# ┗━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┛

@tool
def calculate_cost(plan: str, users: int, months: int, annual: bool) -> str:  #TODO 2: 이 Tool을 완성하세요
    """플랜, 인원, 기간, 결제 방식을 기반으로 정확한 비용을 계산합니다."""
    # 여기에 비용 계산 로직을 작성하세요
    # 1. plan에 따라 인당 단가 결정
    # 2. users에 따라 볼륨 할인율 적용
    # 3. annual이면 추가 20% 할인
    # 4. 총 비용 = 인당 단가 × users × months (할인 적용 후)
    return "비용 계산 로직을 구현하세요"


tools = [search_knowledge, calculate_cost]  #TODO 2: Tool을 추가로 만들었다면 이 리스트에 등록하세요


# ┏━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┓
# ┃  #TODO 3 — Agent에게 작업을 지시하세요                        ┃
# ┃                                                             ┃
# ┃  예시:                                                       ┃
# ┃    "Pro 플랜 40명 연간결제 시 총 비용 알려줘"                ┃
# ┃    "월 50만원 예산이면 어떤 플랜이 좋아?"                     ┃
# ┗━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┛

USER_REQUEST = ""  #TODO 3: Agent에게 보낼 요청을 작성하세요
