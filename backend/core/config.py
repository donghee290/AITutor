from pydantic_settings import BaseSettings
from functools import lru_cache


class Settings(BaseSettings):
    # LLM
    openai_api_key: str

    # RAG
    chroma_host: str = "localhost"
    chroma_port: int = 8001
    chroma_collection: str = "learning_concepts"
    chroma_image_collection: str = "pdf_images"
    embedding_model: str = "text-embedding-3-large"
    rag_light_k: int = 3
    rag_deep_k: int = 6

    # Neo4j
    neo4j_uri: str = "bolt://localhost:7687"
    neo4j_user: str = "neo4j"
    neo4j_password: str

    # External APIs
    serpapi_key: str = ""
    youtube_api_key: str = ""

    # Runtime behavior
    media_cooldown_turns: int = 3
    progress_complete_threshold: float = 100.0

    class Config:
        env_file = ".env"


@lru_cache
def get_settings() -> Settings:
    return Settings()