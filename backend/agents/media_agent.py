from __future__ import annotations

import json
from typing import Any
from openai import OpenAI
from core.config import get_settings
from core.state import TutorState, MediaPayload, MediaType, TelemetryRecord
from utils.cost_calculator import call_openai_with_cost_log
from rag.retriever import retrieve_pdf_images

_settings = get_settings()
_client = OpenAI(api_key=_settings.openai_api_key)


# ── 공통 설정 ────────────────────────────────────────────────────────────
_TRUSTED_DOMAINS = [
    "nih.gov", "who.int", "mayoclinic.org",
    "medlineplus.gov", "healthline.com", "webmd.com",
    "khanacademy.org", "ted.com", "britannica.com",
]

_YOUTUBE_CHANNEL_WHITELIST = [
    "Khan Academy",
    "TED-Ed",
    "CrashCourse",
    "Professor Dave Explains",
]


# ── 내부 유틸 ────────────────────────────────────────────────────────────
def _normalize_text(value: str) -> str:
    return (value or "").strip().lower()


def _get_recent_visible_text(state: TutorState, max_turns: int = 4) -> str:
    recent = state.visible_history[-max_turns:]
    if not recent:
        return "없음"
    return "\n".join(f"[{t.role}] {t.content[:200]}" for t in recent)


def _build_media_query(state: TutorState, mtype: MediaType) -> str:
    concept = state.profile.current_concept_label
    # 사용자 마지막 발화에서 핵심 키워드 추출 시도 (간단한 방식)
    last_user_msg = ""
    for turn in reversed(state.visible_history):
        if turn.role == "user":
            last_user_msg = turn.content
            break
    
    # 기본 베이스: 학습 컨셉
    base = concept
    if state.misconception:
        base = f"{concept} {state.misconception}"
    
    # 타입별 최적화된 검색어 생성
    if mtype == "diagram":
        return f"{base} 구조도 다이어그램"
    if mtype == "table":
        return f"{base} 비교표 요약"
    if mtype == "image":
        # 사용자가 구체적으로 무엇을 그려달라고 했는지 언급했다면 그 내용을 포함
        if len(last_user_msg) > 2 and len(last_user_msg) < 50:
            return f"{last_user_msg} {concept} 시각 자료"
        return f"{base} 핵심 이미지 자료"
    if mtype == "video":
        return f"{base} 핵심 설명 강의 영상"
    
    return base


def _decide_media_type(state: TutorState) -> MediaType:
    hint = state.media_hint

    if hint and hint != "none":
        return hint

    if state.turn_type == "comparison":
        return "table"
    if state.turn_type == "procedure":
        return "video"
    if state.turn_type == "concept_question":
        return "diagram"

    return "none"


def _is_duplicate(state: TutorState, query: str, content: str, source_url: str | None) -> bool:
    normalized_query = _normalize_text(query)
    normalized_content = _normalize_text(content)
    normalized_source = _normalize_text(source_url or "")

    if normalized_query and normalized_query in {_normalize_text(q) for q in state.shown_media_queries}:
        return True

    if normalized_content and normalized_content in {_normalize_text(u) for u in state.shown_media_urls}:
        return True

    if normalized_source and normalized_source in {_normalize_text(u) for u in state.shown_media_urls}:
        return True

    return False


# ── Diagram (Mermaid) ────────────────────────────────────────────────────
def _generate_diagram(state: TutorState, query: str, rag_chunks: list[str], recent_text: str) -> Any:
    context = "\n".join(f"- {c}" for c in rag_chunks[:4]) if rag_chunks else "- 참고 지식 없음"

    DIAGRAM_PROMPT = f"""다음 학습 개념에 대한 Mermaid 다이어그램 코드를 생성하라.

[개념]
{query}

[참고 지식]
{context}

[최근 대화]
{recent_text}

[규칙]
- 과정/흐름/구조 설명일 때만 생성
- flowchart TD 또는 graph LR 형식만 사용
- 코드 블록 없이 순수 Mermaid 코드만 반환
- 최대 20개 노드
- 초심자도 이해할 수 있도록 단순한 구조 유지
- 장식성 문구 금지
- 사실 관계는 참고 지식 범위 안에서만 표현
"""

    resp = call_openai_with_cost_log(
        client=_client,
        session_id=getattr(state, "session_id", "unknown"),
        turn_id=len([t for t in state.visible_history if t.role == "user"]),
        agent="media:diagram",
        model="gpt-5.4",
        request={
            "max_completion_tokens": 500,
            "messages": [{"role": "user", "content": DIAGRAM_PROMPT}],
        }
    )
    return resp


# ── Table (Markdown) ─────────────────────────────────────────────────────
def _generate_table(state: TutorState, query: str, rag_chunks: list[str], recent_text: str) -> Any:
    context = "\n".join(f"- {c}" for c in rag_chunks[:5]) if rag_chunks else "- 참고 지식 없음"

    TABLE_PROMPT = f"""다음 학습 개념에 대한 Markdown 비교 표를 생성하라.

[개념]
{query}

[참고 지식]
{context}

[최근 대화]
{recent_text}

[규칙]
- 비교/차이 설명일 때만 생성
- 순수 Markdown 표만 반환
- table border 필수
- 최대 5열, 최대 10행
- 핵심 차이점/구분점만 담기
- 장황한 설명 금지
- 사실 관계는 참고 지식 범위 안에서만 표현
"""

    # 턴 번호 통일: 사용자 메시지 개수 기준
    current_turn_index = len([t for t in state.visible_history if t.role == "user"])

    resp = call_openai_with_cost_log(
        client=_client,
        session_id=getattr(state, "session_id", "unknown"),
        turn_id=current_turn_index,
        agent="media:table",
        model="gpt-5.4",
        request={
            "max_completion_tokens": 500,
            "messages": [{"role": "user", "content": TABLE_PROMPT}],
        }
    )
    return resp


# ── Image Search (Local PDF + SerpAPI Fallback) ──────────────────────────
def _search_image(state: TutorState, query: str) -> dict:
    # 1. 로컬 PDF 이미지 검색 우선 시도
    concept_id = state.profile.current_concept_id
    local_images = retrieve_pdf_images(query, concept_id)
    
    if local_images:
        # 가장 연관성 높은 첫 번째 이미지 사용
        img = local_images[0]
        base_url = "http://localhost:8000" # 실 개발 환경 포트
        return {
            "content": f"{base_url}{img['image_path']}",
            "source_name": "교과서 자료",
            "source_url": None,
        }

    # 2. 결과가 없으면 외부 검색(SerpAPI) 수행
    if not _settings.serpapi_key:
        return {}

    try:
        from serpapi import GoogleSearch

        params = {
            "engine": "google_images",
            "q": query,
            "api_key": _settings.serpapi_key,
            "num": 5,
            "safe": "active",
        }
        results = GoogleSearch(params).get_dict()
        images = results.get("images_results", [])

        for img in images:
            source_url = img.get("link", "") or img.get("original", "")
            if any(domain in source_url for domain in _TRUSTED_DOMAINS):
                return {
                    "content": img.get("thumbnail", img.get("original", "")),
                    "source_name": img.get("source", "Google Images"),
                    "source_url": source_url,
                }

        if images:
            img = images[0]
            return {
                "content": img.get("thumbnail", img.get("original", "")),
                "source_name": img.get("source", "Google Images"),
                "source_url": img.get("link", img.get("original", "")),
            }

        return {}
    except Exception:
        return {}


# ── Video Search (YouTube Data API) ──────────────────────────────────────
def _search_video(query: str) -> dict:
    if not _settings.serpapi_key:
        return {}

    try:
        from serpapi import GoogleSearch

        params = {
            "engine": "youtube",
            "search_query": query,
            "api_key": _settings.serpapi_key,
            "hl": "ko"
        }
        results = GoogleSearch(params).get_dict()
        videos = results.get("video_results", [])
        
        if not videos:
            return {}

        for video in videos:
            channel = video.get("channel", {}).get("name", "")
            vid_id = video.get("video_id", "")
            if not vid_id:
                continue

            if any(allowed.lower() in channel.lower() for allowed in _YOUTUBE_CHANNEL_WHITELIST):
                return {
                    "content": f"https://www.youtube.com/embed/{vid_id}",
                    "source_name": channel,
                    "source_url": f"https://www.youtube.com/watch?v={vid_id}",
                }

        video = videos[0]
        vid_id = video.get("video_id", "")
        if not vid_id:
            return {}

        return {
            "content": f"https://www.youtube.com/embed/{vid_id}",
            "source_name": video.get("channel", {}).get("name", "YouTube"),
            "source_url": f"https://www.youtube.com/watch?v={vid_id}",
        }
    except Exception:
        return {}


# ── 메인 노드 ────────────────────────────────────────────────────────────
def media_agent_node(state: TutorState) -> dict:
    if isinstance(state, dict):
        state = TutorState(**state)

    if not state.media_gate:
        return {
            "needs_media": False,
            "media_type": "none",
            "media_query": "",
            "media_payload": None,
        }

    mtype = _decide_media_type(state)
    if mtype == "none":
        return {
            "needs_media": False,
            "media_type": "none",
            "media_query": "",
            "media_payload": None,
        }

    query = _build_media_query(state, mtype)
    recent_text = _get_recent_visible_text(state)
    chunks = state.rag_chunks

    content = ""
    source_name = None
    source_url = None
    telemetry = None

    try:
        if mtype == "diagram":
            resp = _generate_diagram(state, query, chunks, recent_text)
            content = (resp.choices[0].message.content or "").strip()
            usage = resp.usage
            if usage:
                current_turn_index = len([t for t in state.visible_history if t.role == "user"])
                telemetry = TelemetryRecord(
                    turn_index=current_turn_index,
                    model="gpt-5.4",
                    prompt_tokens=getattr(usage, "prompt_tokens", 0),
                    cached_tokens=getattr(resp, "cached_tokens", 0),
                    completion_tokens=getattr(usage, "completion_tokens", 0),
                    reasoning_tokens=getattr(resp, "reasoning_tokens", 0),
                    total_tokens=getattr(usage, "total_tokens", 0),
                    estimated_cost=getattr(resp, "estimated_cost", 0.0),
                    latency_ms=getattr(resp, "latency_ms", 0),
                )

        elif mtype == "table":
            resp = _generate_table(state, query, chunks, recent_text)
            content = (resp.choices[0].message.content or "").strip()
            usage = resp.usage
            if usage:
                current_turn_index = len([t for t in state.visible_history if t.role == "user"])
                telemetry = TelemetryRecord(
                    turn_index=current_turn_index,
                    model="gpt-5.4",
                    prompt_tokens=getattr(usage, "prompt_tokens", 0),
                    cached_tokens=getattr(resp, "cached_tokens", 0),
                    completion_tokens=getattr(usage, "completion_tokens", 0),
                    reasoning_tokens=getattr(resp, "reasoning_tokens", 0),
                    total_tokens=getattr(usage, "total_tokens", 0),
                    estimated_cost=getattr(resp, "estimated_cost", 0.0),
                    latency_ms=getattr(resp, "latency_ms", 0),
                )

        elif mtype == "image":
            res = _search_image(state, query)
            content = res.get("content", "")
            source_name = res.get("source_name")
            source_url = res.get("source_url")

        elif mtype == "video":
            res = _search_video(query)
            content = res.get("content", "")
            source_name = res.get("source_name")
            source_url = res.get("source_url")

    except Exception as e:
        print(f"[MediaAgent] failed for type={mtype}: {e}")
        return {
            "needs_media": False,
            "media_type": "none",
            "media_query": "",
            "media_payload": None,
        }

    if not content:
        return {
            "needs_media": False,
            "media_type": "none",
            "media_query": query,
            "media_payload": None,
        }

    if _is_duplicate(state, query, content, source_url):
        return {
            "needs_media": False,
            "media_type": "none",
            "media_query": query,
            "media_payload": None,
        }

    payload = MediaPayload(
        type=mtype,
        content=content,
        source_name=source_name,
        source_url=source_url,
        query=query,
    )

    cache_urls = []
    if source_url:
        cache_urls.append(source_url)
    elif content.startswith("http"):
        cache_urls.append(content)

    result = {
        "needs_media": True,
        "media_type": mtype,
        "media_query": query,
        "media_payload": payload,
        "shown_media_queries": [query],
        "shown_media_urls": cache_urls,
    }
    
    if telemetry:
        result["telemetry_history"] = [telemetry]
        
    return result