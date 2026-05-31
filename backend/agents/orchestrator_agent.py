from __future__ import annotations

import json
from openai import OpenAI
from core.config import get_settings
from core.state import TutorState, TurnType, RetrievalMode
from utils.cost_calculator import call_openai_with_cost_log

_settings = get_settings()
_client = OpenAI(api_key=_settings.openai_api_key)


ORCHESTRATOR_PROMPT = """당신은 인공지능 튜터 시스템의 Orchestrator이다.
사용자의 의도를 분석하여 다음 분류를 수행하라.

[입력]
컨셉: {concept_label}
대화: {recent_history}
사용자: {last_user_message}

[분류 규칙]
1. turn_type: 사용자의 발화가 질문(concept_question), 답변(answer_attempt), 비교(comparison), 절차(procedure), 자기성찰(reflection) 중 어디에 가까운지 판단하라.
2. retrieval_mode: 외부 지식 검색이 필요한가? (none: 불필요, light: 일반 확인, deep: 심층 분석)
3. media_gate: 사용자가 시각 자료(그림, 표, 영상, 다이어그램)를 요청했거나, 시각적 설명이 학습에 유용한 상황인가? (true/false)

[출력 JSON]
{{
  "turn_type": "...",
  "retrieval_mode": "...",
  "media_gate": true|false,
  "reason": "분류 근거"
}}
"""



def _get_last_user_message(state: TutorState) -> str:
    for turn in reversed(state.visible_history):
        if turn.role == "user":
            return turn.content
    return ""


def _build_recent_history(state: TutorState, max_turns: int = 6) -> str:
    recent = state.visible_history[-max_turns:]
    if not recent:
        return "없음"

    return "\n".join(
        f"[{turn.role.upper()}] {turn.content[:200]}"
        for turn in recent
    )


from core.state import TutorState, TurnType, RetrievalMode, TelemetryRecord


def orchestrator_node(state: TutorState) -> dict:
    """현재 턴을 분류하고 retrieval/media gate를 결정한다."""
    if isinstance(state, dict):
        state = TutorState(**state)

    profile = state.profile
    last_user_message = _get_last_user_message(state)
    recent_history = _build_recent_history(state)

    prompt = ORCHESTRATOR_PROMPT.format(
        concept_label=profile.current_concept_label,
        recent_history=recent_history,
        last_user_message=last_user_message or "없음",
    )

    # 턴 번호 통일: 사용자 메시지 개수 기준
    current_turn_index = len([t for t in state.visible_history if t.role == "user"])
    
    resp = call_openai_with_cost_log(
        client=_client,
        session_id=getattr(state, "session_id", "unknown"),
        turn_id=current_turn_index,
        agent="orchestrator",
        model="gpt-5.4",
        request={
            "max_completion_tokens": 100,
            "reasoning_effort": "none",
            "messages": [
                {"role": "system", "content": ORCHESTRATOR_PROMPT},
                {"role": "user", "content": prompt},
            ],
            "response_format": {"type": "json_object"},
        }
    )

    raw = resp.choices[0].message.content.strip()
    usage = resp.usage

    default_result = {
        "turn_type": "unknown",
        "retrieval_mode": "light",
        "media_gate": False,
    }

    try:
        data = json.loads(raw)
    except json.JSONDecodeError:
        return default_result

    turn_type: TurnType = data.get("turn_type", "unknown")
    retrieval_mode: RetrievalMode = data.get("retrieval_mode", "light")
    media_gate: bool = bool(data.get("media_gate", False))

    # Telemetry 기록 생성
    telemetry = None
    if usage:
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

    result = {
        "turn_type": turn_type,
        "retrieval_mode": retrieval_mode,
        "media_gate": media_gate,
        "needs_media": False,
        "media_type": "none",
        "media_query": "",
        "media_payload": None,
    }

    if telemetry:
        result["telemetry_history"] = [telemetry]

    return result
