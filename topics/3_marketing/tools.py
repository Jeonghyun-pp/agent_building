"""
Tool 함수 — 마케팅 성과 분석봇

캠페인 데이터로 핵심 마케팅 지표를 계산하는 도구
"""

from langchain_core.tools import tool


# ┏━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┓
# ┃  #TODO 2 — 마케팅 지표 계산 Tool을 만드세요                    ┃
# ┃                                                             ┃
# ┃  search_knowledge(RAG 검색)는 rag.py에 이미 만들어져 있습니다.┃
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
