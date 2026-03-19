"""
RAG 검색 엔진 (수정하지 마세요)

Knowledge Base의 데이터를 임베딩(벡터)으로 변환한 뒤,
질문과 가장 유사한 항목을 찾아 반환합니다.

작동 원리:
  1. 텍스트 → 숫자 벡터로 변환 (임베딩)
  2. 질문도 같은 방식으로 벡터 변환
  3. 두 벡터의 유사도(코사인)를 계산
  4. 가장 유사한 상위 3개를 반환
"""

import os
from langchain_core.tools import tool
from openai import OpenAI
from config import OPENROUTER_BASE_URL
from knowledge import KNOWLEDGE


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
    """Knowledge Base에서 질문과 관련된 정보를 검색합니다. 규격, 기준, 정책 등을 찾을 때 사용하세요."""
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
