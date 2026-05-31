from __future__ import annotations

from typing import Annotated, Literal, Optional
from pydantic import BaseModel, Field
import operator


# ── 공통 타입 ────────────────────────────────────────────────────────────
RoleType = Literal["user", "assistant"]
MediaType = Literal["diagram", "table", "image", "video", "none"]
TurnType = Literal[
    "answer_attempt",
    "concept_question",
    "comparison",
    "procedure",
    "reflection",
    "off_topic",
    "unknown",
]
RetrievalMode = Literal["none", "light", "deep"]

response_mode: str = ""

# ── 학습자 프로필 ────────────────────────────────────────────────────────
class LearnerProfile(BaseModel):
    level: Literal["beginner", "intermediate", "advanced"] = "beginner"
    age_group: Literal["child", "teen", "adult", "senior"] = "adult"
    difficulty: Literal["easy", "normal", "hard"] = "normal"
    current_concept_id: str
    current_concept_label: str
    completed_concept_ids: list[str] = Field(default_factory=list)
    mastered_entity_ids: list[str] = Field(default_factory=list)
    mastery_scores: dict[str, float] = Field(default_factory=dict) # entity_id -> 0.0~1.0


# ── 사용자에게 실제로 보이는 대화 기록 ────────────────────────────────────
class VisibleTurnRecord(BaseModel):
    role: RoleType
    content: str


# ── 내부 평가 기록 ───────────────────────────────────────────────────────
class EvalTurnRecord(BaseModel):
    turn_index: int
    score_delta: float = 0.0
    misconception: Optional[str] = None
    media_hint: MediaType = "none"


# ── 운영 로그 / 텔레메트리 ───────────────────────────────────────────────
class TelemetryRecord(BaseModel):
    turn_index: int
    model: str
    prompt_tokens: int = 0
    cached_tokens: int = 0
    completion_tokens: int = 0
    reasoning_tokens: int = 0
    total_tokens: int = 0
    estimated_cost: float = 0.0
    latency_ms: int = 0


# ── 매체자료 ─────────────────────────────────────────────────────────────
class MediaPayload(BaseModel):
    type: MediaType = "none"
    content: str = ""   # diagram/table: raw text, image/video: URL or embed
    source_name: Optional[str] = None
    source_url: Optional[str] = None
    query: str = ""


# ── LangGraph 공유 상태 ──────────────────────────────────────────────────
class TutorState(BaseModel):
    # Unique identifier for the whole tutoring session (used for cost logs)
    session_id: str = ""
    # 학습자 정보
    profile: LearnerProfile

    # 1) 사용자에게 보이는 대화 히스토리
    visible_history: Annotated[list[VisibleTurnRecord], operator.add] = Field(default_factory=list)

    # 2) 내부 평가 히스토리
    eval_history: Annotated[list[EvalTurnRecord], operator.add] = Field(default_factory=list)

    # 3) 운영 로그 / 토큰 비용
    telemetry_history: Annotated[list[TelemetryRecord], operator.add] = Field(default_factory=list)

    # 현재 턴 제어 정보 (Orchestrator가 채움)
    turn_type: TurnType = "unknown"
    retrieval_mode: RetrievalMode = "none"
    media_gate: bool = False

    # 현재 턴 RAG 컨텍스트
    rag_chunks: list[str] = Field(default_factory=list)

    # 현재 튜터 응답 (Plain Text 또는 Structured Dict)
    tutor_response: str | dict = ""

    # 현재 턴 내부 평가값
    score_delta: float = 0.0
    misconception: Optional[str] = None
    media_hint: MediaType = "none"

    # 미디어 관련
    needs_media: bool = False
    media_type: MediaType = "none"
    media_query: str = ""
    media_payload: Optional[MediaPayload] = None
    last_media_turn: int = -999

    # 중복 방지 캐시
    shown_media_urls: list[str] = Field(default_factory=list)
    shown_media_queries: list[str] = Field(default_factory=list)

    # 학습 진행 상태
    progress: float = 0.0
    misconceptions: Annotated[list[str], operator.add] = Field(default_factory=list)
    concept_entities: list[dict] = Field(default_factory=list)
    mastered_entities_in_turn: list[str] = Field(default_factory=list)
    concept_completed: bool = False
    next_concept_ids: list[str] = Field(default_factory=list)