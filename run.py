"""
AI Agent Workshop - 서버 실행 파일
이 파일은 수정하지 않아도 됩니다!

사용법:
  1. pip install -r requirements.txt
  2. agent.py, tools.py 에서 TODO를 채우세요
  3. python run.py
  4. 브라우저에서 http://localhost:8000 을 여세요
"""

import json
import os
import asyncio
import importlib
import traceback

from fastapi import FastAPI, Query
from fastapi.responses import StreamingResponse, HTMLResponse
from fastapi.staticfiles import StaticFiles

app = FastAPI()


_embedding_cache_backup = {}

def load_agent_module():
    """agent.py 및 관련 모듈을 (재)로드하여 최신 코드를 반영합니다."""
    global _embedding_cache_backup

    # 의존성 순서대로 import
    import config
    import knowledge
    import rag
    import tools as tools_module
    import agent as agent_module

    # reload 전에 임베딩 캐시를 백업
    _embedding_cache_backup = rag._embedding_cache.copy()

    # 의존성 순서대로 reload (참가자가 편집할 수 있는 파일 모두 반영)
    importlib.reload(config)
    importlib.reload(knowledge)
    importlib.reload(rag)
    importlib.reload(tools_module)
    importlib.reload(agent_module)

    # reload 후 캐시 복원
    rag._embedding_cache = _embedding_cache_backup

    return agent_module


def build_agent(agent_module):
    """LangGraph Agent를 구성합니다."""
    from langgraph.graph import StateGraph, MessagesState, START, END
    from langgraph.prebuilt import ToolNode
    from langchain_openai import ChatOpenAI

    tools = agent_module.tools
    system_prompt = agent_module.SYSTEM_PROMPT
    model = getattr(agent_module, "MODEL", "openai/gpt-4o-mini")

    llm = ChatOpenAI(
        model=model,
        temperature=0,
        openai_api_key=os.environ.get("OPENROUTER_API_KEY"),
        openai_api_base="https://openrouter.ai/api/v1",
    )
    llm_with_tools = llm.bind_tools(tools)

    def agent_node(state: MessagesState):
        messages = [{"role": "system", "content": system_prompt}] + state["messages"]
        return {"messages": [llm_with_tools.invoke(messages)]}

    def should_continue(state: MessagesState):
        last = state["messages"][-1]
        if hasattr(last, "tool_calls") and last.tool_calls:
            return "tools"
        return END

    graph = StateGraph(MessagesState)
    graph.add_node("agent", agent_node)
    graph.add_node("tools", ToolNode(tools))
    graph.add_edge(START, "agent")
    graph.add_conditional_edges("agent", should_continue, ["tools", END])
    graph.add_edge("tools", "agent")
    return graph.compile()


def sse_event(data: dict) -> str:
    return f"data: {json.dumps(data, ensure_ascii=False)}\n\n"


@app.get("/api/info")
def get_info():
    """Agent 설정 정보를 반환합니다."""
    try:
        m = load_agent_module()
        import knowledge
        return {
            "name": getattr(m, "AGENT_NAME", None) or "Agent",
            "systemPrompt": getattr(m, "SYSTEM_PROMPT", ""),
            "tools": [
                {"name": t.name, "description": t.description}
                for t in getattr(m, "tools", [])
            ],
            "knowledge": getattr(knowledge, "KNOWLEDGE", []),
            "userRequest": getattr(m, "USER_REQUEST", ""),
            "model": getattr(m, "MODEL", "openai/gpt-4o-mini"),
        }
    except Exception as e:
        return {"error": str(e)}


@app.get("/api/run")
async def run_agent(request: str = Query(default="")):
    """Agent를 실행하고 SSE로 실행 과정을 스트리밍합니다."""

    async def generate():
        try:
            m = load_agent_module()
            user_request = request or getattr(m, "USER_REQUEST", "안녕하세요")
            agent_app = build_agent(m)

            yield sse_event({
                "type": "system",
                "content": f"Agent '{m.AGENT_NAME}' 실행을 시작합니다...",
            })
            await asyncio.sleep(0.3)

            yield sse_event({
                "type": "user",
                "content": user_request,
            })
            await asyncio.sleep(0.5)

            loop_count = 0
            for event in agent_app.stream(
                {"messages": [("user", user_request)]},
                stream_mode="updates",
            ):
                for node_name, output in event.items():
                    messages = output.get("messages", [])
                    for msg in messages:
                        if node_name == "agent":
                            if hasattr(msg, "tool_calls") and msg.tool_calls:
                                loop_count += 1
                                # Think step
                                think_text = msg.content
                                if not think_text:
                                    tool_names = [tc["name"] for tc in msg.tool_calls]
                                    think_text = f"[반복 {loop_count}] 다음 도구를 사용하기로 결정했습니다: {', '.join(tool_names)}"
                                yield sse_event({
                                    "type": "think",
                                    "content": think_text,
                                    "loop": loop_count,
                                })
                                await asyncio.sleep(0.8)

                                # Act step(s)
                                for tc in msg.tool_calls:
                                    args_str = json.dumps(tc["args"], ensure_ascii=False)
                                    yield sse_event({
                                        "type": "act",
                                        "content": f"{tc['name']}({args_str})",
                                        "toolName": tc["name"],
                                        "loop": loop_count,
                                    })
                                    await asyncio.sleep(0.5)

                            elif msg.content:
                                # Final answer
                                yield sse_event({
                                    "type": "answer",
                                    "content": msg.content,
                                })

                        elif node_name == "tools":
                            # Observe step
                            content = msg.content if isinstance(msg.content, str) else str(msg.content)
                            tool_name = ""
                            if hasattr(msg, "name"):
                                tool_name = msg.name
                            yield sse_event({
                                "type": "observe",
                                "content": content[:2000],
                                "toolName": tool_name,
                                "loop": loop_count,
                            })
                            await asyncio.sleep(0.5)

            yield sse_event({"type": "done"})

        except Exception as e:
            yield sse_event({
                "type": "error",
                "content": f"오류 발생: {str(e)}\n\n{traceback.format_exc()}",
            })
            yield sse_event({"type": "done"})

    return StreamingResponse(
        generate(),
        media_type="text/event-stream",
        headers={
            "Cache-Control": "no-cache",
            "Connection": "keep-alive",
            "X-Accel-Buffering": "no",
        },
    )


# Static files (index.html)
app.mount("/", StaticFiles(directory="static", html=True), name="static")


if __name__ == "__main__":
    import sys
    import io
    import uvicorn

    # Fix Windows encoding
    if sys.platform == "win32":
        sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")
        sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding="utf-8", errors="replace")

    # Load agent info for startup message
    try:
        m = load_agent_module()
        agent_name = getattr(m, "AGENT_NAME", "Agent")
        tool_names = [t.name for t in getattr(m, "tools", [])]
        model = getattr(m, "MODEL", "openai/gpt-4o-mini")
        print()
        print("  AI Agent Workshop")
        print("  " + "-" * 40)
        print(f"  Agent:  {agent_name}")
        print(f"  Model:  {model}")
        print(f"  Tools:  {', '.join(tool_names)}")
        print("  " + "-" * 40)
        print("  >>> http://localhost:8000 <<<")
        print()
    except Exception as e:
        print(f"\n  agent.py load error: {e}\n")

    uvicorn.run(app, host="0.0.0.0", port=8000)
