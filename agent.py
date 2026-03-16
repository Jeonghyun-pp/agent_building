"""
AI Agent Workshop - 나만의 Agent 만들기

이 파일에서 #TODO 부분을 수정하면 나만의 AI Agent가 완성됩니다!
수정할 곳은 3군데뿐입니다. #TODO 를 검색해서 찾아보세요.
"""

import os
from langchain_core.tools import tool
import requests

# 설정 (강사가 사전에 세팅 - 수정하지 마세요)
os.environ["OPENAI_API_KEY"] = "your-api-key-here"
MODEL = "gpt-4o-mini"


# ┏━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┓
# ┃  #TODO 1 — Agent의 이름과 역할을 정의하세요                    ┃
# ┃                                                             ┃
# ┃  AGENT_NAME    : 브라우저에 표시되는 이름                      ┃
# ┃  SYSTEM_PROMPT : Agent의 역할, 행동 방식, 답변 스타일 지시     ┃
# ┃                                                             ┃
# ┃  좋은 시스템 프롬프트란?                                      ┃
# ┃    - Agent의 전문 분야를 명확히 정의                          ┃
# ┃    - 도구를 활용하라고 지시                                   ┃
# ┃    - 답변 스타일/언어를 지정                                  ┃
# ┗━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┛

AGENT_NAME = "여행 플래너"  #TODO 1-1: Agent 이름을 지어주세요

SYSTEM_PROMPT = """
당신은 여행 계획 전문 AI Agent입니다.

당신의 목표는 사용자의 여행 계획을 도와주는 것입니다.
반드시 도구를 활용하여 실제 정보를 기반으로 답변하세요.

규칙:
- 날씨 정보가 필요하면 get_weather 도구를 사용하세요
- 추가 정보가 필요하면 search_places 도구를 사용하세요
- 한국어로 답변하세요
- 답변은 구체적이고 실용적으로 작성하세요
"""  #TODO 1-2: 시스템 프롬프트를 수정하세요


# ┏━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┓
# ┃  #TODO 2 — Agent가 사용할 Tool을 만드세요 (최소 2개)          ┃
# ┃                                                             ┃
# ┃  Tool 만드는 법:                                             ┃
# ┃    1. @tool 데코레이터를 붙인다                               ┃
# ┃    2. docstring("""설명""")을 반드시 작성한다                  ┃
# ┃       -> LLM이 이 설명을 보고 어떤 도구를 쓸지 결정합니다!     ┃
# ┃    3. 실제 API를 호출하거나, 시뮬레이션 데이터를 반환해도 OK   ┃
# ┃                                                             ┃
# ┃  사용 가능한 공개 API:                                       ┃
# ┃    - 날씨: requests.get("https://wttr.in/서울?format=j1")    ┃
# ┃    - 환율: requests.get("https://open.er-api.com/v6/latest/USD")  ┃
# ┃    - 위키: requests.get("https://ko.wikipedia.org/api/rest_v1/page/summary/주제")  ┃
# ┃    - 또는 dict로 시뮬레이션 데이터를 반환해도 됩니다!          ┃
# ┗━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┛

@tool
def get_weather(city: str) -> str:  #TODO 2: 이 Tool을 수정하거나 새로 만드세요
    """도시의 현재 날씨 정보를 조회합니다. 여행 계획 시 날씨 확인에 사용하세요."""
    try:
        resp = requests.get(
            f"https://wttr.in/{city}?format=j1",
            timeout=5,
            headers={"Accept-Language": "ko"},
        )
        data = resp.json()
        current = data["current_condition"][0]
        temp = current["temp_C"]
        desc = current["weatherDesc"][0]["value"]
        humidity = current["humidity"]
        return f"{city} 현재 날씨: {temp}°C, {desc}, 습도 {humidity}%"
    except Exception:
        return f"{city} 날씨: 18°C, 맑음 (시뮬레이션 데이터)"


@tool
def search_places(query: str) -> str:  #TODO 2: 이 Tool을 수정하거나 새로 만드세요
    """장소나 여행지 정보를 검색합니다. 관광지, 맛집, 활동 등을 찾을 때 사용하세요."""
    return f"'{query}' 검색 결과: 1. 경복궁 - 조선시대 대표 궁궐 2. 북촌한옥마을 - 전통 한옥 거리 3. 광장시장 - 전통 시장 먹거리"


tools = [get_weather, search_places]  #TODO 2: 만든 Tool을 이 리스트에 등록하세요


# ┏━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┓
# ┃  #TODO 3 — Agent에게 작업을 지시하세요                        ┃
# ┃                                                             ┃
# ┃  이 요청은 브라우저 UI에 기본값으로 표시됩니다.                ┃
# ┃  UI에서 직접 수정해서 다른 요청을 보낼 수도 있습니다.          ┃
# ┗━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┛

USER_REQUEST = "서울 날씨를 확인하고, 오늘 하기 좋은 활동을 추천해줘"  #TODO 3: 요청을 수정하세요
