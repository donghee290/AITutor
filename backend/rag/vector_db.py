import chromadb
import hashlib
from typing import List, Optional
from core.config import get_settings
from openai import OpenAI

_settings = get_settings()
_client = OpenAI(api_key=_settings.openai_api_key)

# ChromaDB 서버가 8001 포트에서 실행 중임을 가정
_chroma_client = chromadb.HttpClient(host=_settings.chroma_host, port=_settings.chroma_port)

def get_embedding(texts: List[str], model="text-embedding-3-small") -> List[List[float]]:
    res = _client.embeddings.create(input=texts, model=model)
    return [d.embedding for d in res.data]

def _get_safe_name(name: str) -> str:
    # 한글 및 특수문자가 포함된 ID를 ChromaDB용 안전한 영숫자 문자열(MD5 해시)로 변환
    hash_object = hashlib.md5(name.encode())
    return "col_" + hash_object.hexdigest()

def add_documents(texts: List[str], collection_name: str, ids: List[str]):
    """ChromaDB에 문서들과 임베딩을 저장합니다."""
    safe_name = _get_safe_name(collection_name)
    collection = _chroma_client.get_or_create_collection(name=safe_name)
    
    embeddings = get_embedding(texts)
    collection.add(
        documents=texts,
        embeddings=embeddings,
        ids=ids
    )

def add_image_documents(contexts: List[str], paths: List[str], collection_name: str):
    """이미지 컨텍스트와 경로를 저장합니다."""
    safe_name = _get_safe_name(collection_name + "_images")
    collection = _chroma_client.get_or_create_collection(name=safe_name)
    ids = [f"img_{i}" for i in range(len(paths))]
    
    embeddings = get_embedding(contexts)
    collection.add(
        documents=contexts,
        embeddings=embeddings,
        metadatas=[{"path": p} for p in paths],
        ids=ids
    )
