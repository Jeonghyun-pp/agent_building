# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Commands

```bash
# Install dependencies
pip install -r requirements.txt

# Run the workshop server
python run.py
# Then open http://localhost:8000
```

## Architecture

This is an AI Agent workshop codebase. The core pattern separates the agent into clearly named files:

```
config.py        → API 설정 (수정 금지)
knowledge.py     → Knowledge Base 데이터 (주제별)
rag.py           → RAG 검색 엔진 + search_knowledge tool (수정 금지)
tools.py         → Tool 함수들 (#TODO 2 - 참가자 편집)
agent.py         → Agent 조립: 이름/프롬프트/tools 등록/요청 (#TODO 1, 3 - 참가자 편집)
run.py           → FastAPI 서버 (수정 금지)
static/index.html → 브라우저 UI
```

### Participant workflow
1. Pick a topic from `topics/` (e.g. `topics/1_qc/`)
2. Copy `agent.py`, `tools.py`, `knowledge.py` from the topic folder to the root
3. Edit `agent.py` (TODO 1: name/prompt, TODO 3: request) and `tools.py` (TODO 2: tool logic)
4. Run `python run.py` and open http://localhost:8000

### Topic templates (`topics/`)
Each topic is a subfolder with 3 files:
- `topics/N_name/agent.py` — Agent identity and request
- `topics/N_name/tools.py` — Domain-specific tool functions
- `topics/N_name/knowledge.py` — Domain knowledge data

Available topics: 1_qc, 2_saas, 3_marketing, 4_estimate, 5_material

### Agent loop (LangGraph)

```
START → agent node → [tool_calls?] → tools node → agent node → ... → END
```

The agent node prepends `SYSTEM_PROMPT` to every invocation. `should_continue` routes to `tools` if the LLM emitted tool calls, otherwise to `END`.

### RAG (`search_knowledge` in `rag.py`)

Embeddings are computed once via `text-embedding-3-small` and cached in `_embedding_cache` (module-level dict in `rag.py`). `run.py` backs up and restores this cache across hot-reloads so re-embedding is avoided.

### Tool contract

Tools are defined with `@tool` from `langchain_core.tools`. The LLM sees only the function signature and docstring — parameter names, types, and the docstring are the full API spec.

### Hot-reload

`run.py` reloads `config` → `knowledge` → `rag` → `tools` → `agent` in dependency order on each request, so participants can edit and refresh without restarting.

## TODO locations

There are exactly 3 `#TODO` markers across 2 files:
1. `agent.py` — `AGENT_NAME` and `SYSTEM_PROMPT` (TODO 1)
2. `tools.py` — `@tool`-decorated function implementation (TODO 2)
3. `agent.py` — `USER_REQUEST` (TODO 3)
