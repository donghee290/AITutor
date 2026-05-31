from __future__ import annotations

import time
import uuid

from fastapi import FastAPI, HTTPException
from fastapi.staticfiles import StaticFiles
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

from core.state import (
    TutorState,
    LearnerProfile,
    VisibleTurnRecord,
)
from graph.graph import tutor_graph
from graph.knowledge_graph import KnowledgeGraph, seed_graph
from db import (
    init_db,
    save_session,
    get_session as db_get_session,
    list_sessions as db_list_sessions,
    SessionRecord,
)

init_db()

app = FastAPI(title="Learning Tutor API", version="0.2.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.mount("/static", StaticFiles(directory="data/static"), name="static")


# ── Request / Response 스키마 ────────────────────────────────────────────
class StartSessionRequest(BaseModel):
    level: str = "beginner"
    age_group: str = "adult"
    difficulty: str = "normal"
    concept_id: str = "concept_A"
    concept_label: str = "개념 A"
    completed_concept_ids: list[str] = []
    mastered_entity_ids: list[str] = []


class StartSessionResponse(BaseModel):
    session_id: str
    title: str
    concept_id: str
    concept_label: str


class SessionStatusResponse(BaseModel):
    title: str
    history: list[dict]
    progress: float
    concept_completed: bool
    mastery_scores: dict[str, float] = {}


class ChatRequest(BaseModel):
    session_id: str
    message: str


class MediaPayloadOut(BaseModel):
    type: str
    content: str
    source_name: str | None = None
    source_url: str | None = None
    query: str | None = None


class ChatResponse(BaseModel):
    tutor_response: str
    progress: float
    concept_completed: bool
    next_concept_ids: list[str]
    media: MediaPayloadOut | None
    mastery_scores: dict[str, float] = {}


class SessionListItem(BaseModel):
    id: str
    title: str
    concept_id: str
    topic_name: str
    created_at: float
    progress: float


# ── 세션 시작 ─────────────────────────────────────────────────────────────
@app.post("/session/start", response_model=StartSessionResponse)
def start_session(req: StartSessionRequest):
    session_id = str(uuid.uuid4())

    profile = LearnerProfile(
        level=req.level,
        age_group=req.age_group,
        difficulty=req.difficulty,
        current_concept_id=req.concept_id,
        current_concept_label=req.concept_label,
        completed_concept_ids=req.completed_concept_ids,
        mastered_entity_ids=req.mastered_entity_ids,
    )

    state = TutorState(profile=profile, session_id=session_id)

    # 첫 진입 시에도 그래프를 한 번 실행해서 선제 질문 생성
    raw_result = tutor_graph.invoke(state)
    result = TutorState(**raw_result) if isinstance(raw_result, dict) else raw_result

    count = sum(
        1
        for s in db_list_sessions()
        if s.state.profile.current_concept_id == req.concept_id
    )
    title = f"{req.concept_label} - {count + 1}"

    session_record = SessionRecord(
        id=session_id,
        title=title,
        created_at=time.time(),
        state=result,
    )
    save_session(session_record)

    kg = KnowledgeGraph()
    try:
        kg.update_progress(req.concept_id, 0.01)
    finally:
        kg.close()

    return StartSessionResponse(
        session_id=session_id,
        title=title,
        concept_id=req.concept_id,
        concept_label=req.concept_label,
    )


# ── 채팅 ─────────────────────────────────────────────────────────────────
@app.post("/chat", response_model=ChatResponse)
def chat(req: ChatRequest):
    record = db_get_session(req.session_id)
    if not record:
        raise HTTPException(status_code=404, detail="세션을 찾을 수 없습니다.")

    state = record.state
    # Ensure session_id is set in the state (overwrites if empty)
    state.session_id = req.session_id

    # 사용자 메시지를 visible_history에 추가
    user_turn = VisibleTurnRecord(role="user", content=req.message)
    state = state.model_copy(
        update={
            "visible_history": state.visible_history + [user_turn],
            "session_id": req.session_id # Redundant but safe
        }
    )

    raw_result = tutor_graph.invoke(state)
    result = TutorState(**raw_result) if isinstance(raw_result, dict) else raw_result

    record.state = result
    save_session(record)

    kg = KnowledgeGraph()
    try:
        kg.update_progress(result.profile.current_concept_id, result.progress)
    finally:
        kg.close()

    media_out = None
    if result.media_payload and result.media_payload.type != "none":
        media_out = MediaPayloadOut(
            type=result.media_payload.type,
            content=result.media_payload.content,
            source_name=getattr(result.media_payload, "source_name", None),
            source_url=getattr(result.media_payload, "source_url", None),
            query=getattr(result.media_payload, "query", None),
        )

    return ChatResponse(
        tutor_response=result.tutor_response,
        progress=result.progress,
        concept_completed=result.concept_completed,
        next_concept_ids=result.next_concept_ids,
        media=media_out,
        mastery_scores=result.profile.mastery_scores,
    )


# ── 가능한 학습 주제 목록 ────────────────────────────────────────────────
@app.get("/topics")
def get_topics():
    import os
    from collections import defaultdict

    base_dir = os.path.dirname(__file__)
    topics_file = os.path.join(base_dir, "data", "topics.txt")

    course_map = defaultdict(list)
    topics = []

    if os.path.exists(topics_file):
        with open(topics_file, "r", encoding="utf-8") as f:
            for line in f:
                line = line.strip()
                if not line or line.startswith("#"):
                    continue

                parts = line.split("|")
                if len(parts) >= 2:
                    course_name = parts[1].strip()
                    chapter_name = parts[2].strip() if len(parts) >= 3 else course_name

                    try:
                        seq = int(parts[3].strip()) if len(parts) >= 4 else len(course_map[course_name]) + 1
                    except ValueError:
                        seq = len(course_map[course_name]) + 1

                    course_map[course_name].append((seq, chapter_name))

        kg = KnowledgeGraph()
        try:
            for course_name, chapters in course_map.items():
                sorted_chapters = sorted(chapters, key=lambda x: x[0])
                chapter_list = []
                for seq, chapter_name in sorted_chapters:
                    chapter_id = KnowledgeGraph.generate_concept_id(course_name, seq, chapter_name)
                    entities = kg.get_entities_for_concept(chapter_id)
                    chapter_list.append({
                        "id": chapter_id,
                        "name": chapter_name,
                        "entities": entities
                    })

                topics.append({
                    "documentId": course_name,
                    "topicName": course_name,
                    "chapters": chapter_list,
                })
        finally:
            kg.close()

    return topics


# ── 세션 상태 조회 ───────────────────────────────────────────────────────
@app.get("/session/{session_id}", response_model=SessionStatusResponse)
def get_session_status_ep(session_id: str):
    record = db_get_session(session_id)
    if not record:
        raise HTTPException(status_code=404, detail="Session not found")

    state = record.state

    history_out = []
    for turn in state.visible_history:
        history_out.append({
            "role": "tutor" if turn.role == "assistant" else "user",
            "content": turn.content,
        })

    # 최신 media_payload가 있고 마지막 턴이 tutor면 붙여줌
    if (
        history_out
        and history_out[-1]["role"] == "tutor"
        and state.media_payload
        and state.media_payload.type != "none"
    ):
        history_out[-1]["media"] = {
            "type": state.media_payload.type,
            "content": state.media_payload.content,
            "source_name": getattr(state.media_payload, "source_name", None),
            "source_url": getattr(state.media_payload, "source_url", None),
            "query": getattr(state.media_payload, "query", None),
        }

    return SessionStatusResponse(
        title=record.title,
        history=history_out,
        progress=state.progress,
        concept_completed=state.concept_completed,
        mastery_scores=state.profile.mastery_scores,
    )


# ── 전체 세션 목록 ───────────────────────────────────────────────────────
@app.get("/sessions", response_model=list[SessionListItem])
def list_sessions_ep():
    sessions_list = db_list_sessions()
    return [
        SessionListItem(
            id=s.id,
            title=s.title,
            concept_id=s.state.profile.current_concept_id,
            topic_name=s.state.profile.current_concept_label,
            created_at=s.created_at,
            progress=s.state.progress,
        )
        for s in sessions_list
    ]


# ── 지식 그래프 조회 ─────────────────────────────────────────────────────
@app.get("/graph")
def get_graph(domain: str = None):
    kg = KnowledgeGraph()
    try:
        data = kg.get_full_graph(domain=domain)

        all_data = kg.get_full_graph(domain=None)
        if not all_data["nodes"]:
            kg.init_schema()
            seed_graph(kg)
            data = kg.get_full_graph(domain=domain)

        return data
    finally:
        kg.close()


@app.get("/graph/{concept_id}")
def get_concept(concept_id: str):
    kg = KnowledgeGraph()
    try:
        concept = kg.get_concept(concept_id)
        if not concept:
            raise HTTPException(status_code=404, detail="컨셉을 찾을 수 없습니다.")

        recs = kg.get_next_recommendations(concept_id)
        entities = kg.get_entities_for_concept(concept_id)
        return {**concept, "recommendations": recs, "entities": entities}
    finally:
        kg.close()


# ── 초기 데이터 시딩 ─────────────────────────────────────────────────────
@app.post("/graph/seed")
def seed():
    kg = KnowledgeGraph()
    try:
        kg.init_schema()
        seed_graph(kg)
    finally:
        kg.close()

    import subprocess
    import sys

    subprocess.run([sys.executable, "-m", "rag.seed"], check=False)

    return {"status": "seeded"}