from __future__ import annotations

import time
import chromadb
from openai import OpenAI

from core.config import get_settings

_settings = get_settings()
_client = OpenAI(api_key=_settings.openai_api_key)


class MyEmbeddingFunction:
    """최신 OpenAI SDK를 사용하는 ChromaDB용 커스텀 임베딩 함수"""
    def __init__(self, model_name: str):
        self.model_name = model_name

    def __call__(self, input: list[str]) -> list[list[float]]:
        # ChromaDB는 input이 텍스트 리스트일 것을 요구함
        res = _client.embeddings.create(input=input, model=self.model_name)
        return [list(data.embedding) for data in res.data]


def _get_collection(name: str | None = None):
    if name is None:
        name = _settings.chroma_collection

    client = chromadb.HttpClient(
        host=_settings.chroma_host,
        port=_settings.chroma_port,
    )

    # HttpClient 환경에서는 임베딩 함수를 명시적으로 등록하기보다 
    # 클라이언트에서 계산해서 넣는 것이 오류가 적음
    return client.get_or_create_collection(name=name)


def retrieve(query: str, concept_id: str, k: int = 4) -> list[str]:
    """
    concept_id에 해당하는 문서 범위에서 query 기반 유사 검색을 수행하고,
    관련 청크 텍스트 리스트를 반환한다.
    """
    query = (query or "").strip()
    if not query:
        query = concept_id

    try:
        collection = _get_collection()
        ef = MyEmbeddingFunction(model_name=_settings.embedding_model)
        query_embeddings = ef([query])

        results = collection.query(
            query_embeddings=query_embeddings,
            n_results=k,
            where={"concept_id": concept_id},
        )
        docs = results.get("documents", [[]])[0]
        return docs or []
    except Exception as e:
        print(f"[RAG] retrieve failed (concept_id={concept_id}): {e}")
        return []


def retrieve_pdf_images(query: str, concept_id: str, k: int = 2) -> list[dict]:
    """
    이미지 맥락 검색을 수행하고, 이미지 메타데이터(파일명 등) 리스트를 반환한다.
    """
    query = (query or "").strip()
    if not query:
        return []

    try:
        collection = _get_collection(_settings.chroma_image_collection)
        ef = MyEmbeddingFunction(model_name=_settings.embedding_model)
        query_embeddings = ef([query])

        results = collection.query(
            query_embeddings=query_embeddings,
            n_results=k,
            where={"concept_id": concept_id},
        )
        metadatas = results.get("metadatas", [[]])[0]
        return metadatas or []
    except Exception as e:
        print(f"[RAG] retrieve_pdf_images failed: {e}")
        return []


def add_documents(
    texts: list[str],
    concept_id: str,
    ids: list[str] | None = None,
) -> None:
    """
    문서 청크를 Chroma에 업로드한다.
    ids를 생략하면 자동 생성한다.
    """
    if not texts:
        return

    collection = _get_collection()
    ef = MyEmbeddingFunction(model_name=_settings.embedding_model)
    embeddings = ef(texts)

    if ids is None:
        ids = [f"{concept_id}_{i}" for i in range(len(texts))]

    collection.add(
        documents=texts,
        embeddings=embeddings,
        ids=ids,
        metadatas=[{"concept_id": concept_id} for _ in texts],
    )


def add_image_documents(
    contexts: list[str],
    image_paths: list[str],
    concept_id: str,
) -> None:
    """
    이미지 맥락과 파일 경로를 Chroma에 저장한다.
    """
    if not contexts:
        return

    collection = _get_collection(_settings.chroma_image_collection)
    ef = MyEmbeddingFunction(model_name=_settings.embedding_model)
    embeddings = ef(contexts)
    
    ids = [f"img_{concept_id}_{i}_{int(time.time())}" for i in range(len(contexts))]
    metadatas = [
        {"concept_id": concept_id, "image_path": path}
        for path in image_paths
    ]

    collection.add(
        documents=contexts,
        embeddings=embeddings,
        ids=ids,
        metadatas=metadatas,
    )