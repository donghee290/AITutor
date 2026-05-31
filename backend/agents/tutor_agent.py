from __future__ import annotations

import json
from openai import OpenAI
from datetime import datetime
from utils.cost_calculator import call_openai_with_cost_log
from core.config import get_settings
from core.state import (
    TutorState,
    VisibleTurnRecord,
    EvalTurnRecord,
    TelemetryRecord,
)
from rag.retriever import retrieve
from graph.knowledge_graph import KnowledgeGraph

_settings = get_settings()
_client = OpenAI(api_key=_settings.openai_api_key)


TUTOR_PROMPT = """당신은 학습자의 이해를 돕는 효율적인 1:1 AI 튜터이다.

[수행 지침]
1. 학습자가 스스로 문제를 해결하고 설명하도록 유도하라. (소크라테스식 대화법)
2. 마스터리 점수({mastery_scores})가 낮은 개념({remaining_entities})을 우선적으로 다뤄라.
3. 설명은 핵심만 간결하게 하고, 질문은 한 번에 하나씩만 던진다.
4. 존댓말을 사용하며 친근하고 전문적인 태도를 유지하라.
5. 한 번에 적은 정보량만 제공하라.

[마스터리 평가 규칙]
- 학습자가 개념을 단순히 읽었다고 해서 1.0을 주지 말 것.
- 학습자가 자신의 언어로 개념을 설명하거나, 실제 상황에 적용하여 정답을 맞혔을 때만 1.0(마스터)으로 업데이트할 것.
- 이해가 부족해 보이면 0.0~0.5 사이의 점수를 유지하며 보충 설명을 제공할 것.

[스타일]
1. 정의나 핵심 개념은 반드시 blockquote(`> `)를 사용하여 강조하라.
2. 가독성을 위해 불필요한 bold 사용을 지양하고 글머리 기호를 활용하라.
3. 섹션 시작 아이콘: 📖 (정의/지식), ❓ (질문)

[출력 형식]
JSON으로 응답하라:
{{
  "student_facing_text": {{
    "tutor_talk": "가이드 멘트",
    "knowledge": "핵심 지식 (필요할 때만 Markdown으로 작성)",
    "interactive_question": "학습자 유도 질문"
  }},
  "mode": "Explain|Guided|Question",
  "evaluation": {{
    "updated_mastery": {{"entity_id": 0.0~1.0}},
    "misconception": "오개념 내용 또는 null",
    "media_hint": "none|diagram|table|image|video" (시각적 자료가 학습에 도움될 때 적극 활용)
  }}
}}

[맥락]
컨셉: {concept_label}
참고 지식: {rag_context}
"""


def _get_last_user_message(state: TutorState) -> str:
    for turn in reversed(state.visible_history):
        if turn.role == "user":
            return turn.content
    return ""


def _build_visible_messages(state: TutorState) -> list[dict]:
    return [
        {"role": turn.role, "content": turn.content}
        for turn in state.visible_history
    ]


def _retrieve_by_mode(state: TutorState, query: str) -> list[str]:
    mode = state.retrieval_mode

    if mode == "none":
        return []

    if mode == "light":
        return retrieve(
            query=query or state.profile.current_concept_label,
            concept_id=state.profile.current_concept_id,
            k=_settings.rag_light_k,
        )

    return retrieve(
        query=query or state.profile.current_concept_label,
        concept_id=state.profile.current_concept_id,
        k=_settings.rag_deep_k,
    )


def tutor_node(state: TutorState) -> dict:
    """학습자 응답을 바탕으로 튜터 응답과 내부 평가값을 생성한다."""
    if isinstance(state, dict):
        state = TutorState(**state)

    profile = state.profile
    last_user_msg = _get_last_user_message(state)

    # 1. 엔티티 정보 로드
    kg = KnowledgeGraph()
    try:
        if not state.concept_entities:
            concept_entities = kg.get_entities_for_concept(profile.current_concept_id)
        else:
            concept_entities = state.concept_entities
    finally:
        kg.close()

    # 2. 마스터리 점수 초기화 및 동기화
    # 기존 리스트 기반 데이터가 있다면 점수로 변환 (최초 1회)
    mastery_scores = dict(profile.mastery_scores)
    all_entity_ids = [e["id"] for e in concept_entities]
    
    # 만약 기존에 리스트(mastered_entity_ids)만 있고 scores가 비어있다면 1.0으로 채워줌 (마이그레이션)
    if not mastery_scores and profile.mastered_entity_ids:
        for eid in profile.mastered_entity_ids:
            mastery_scores[eid] = 1.0

    # 이 챕터에 속한 엔티티들만 필터링하여 프롬프트에 제공
    current_mastery = {eid: mastery_scores.get(eid, 0.0) for eid in all_entity_ids}
    remaining_info = [e for e in concept_entities if current_mastery.get(e["id"], 0.0) < 1.0]

    # 3. retrieval_mode에 따라 RAG 수행
    chunks = _retrieve_by_mode(state, last_user_msg)
    rag_context = "\n".join(f"- {c}" for c in chunks) if chunks else "- 참고 지식 없음"

    # 4. system prompt 구성
    mastery_str = ", ".join([f"{eid}: {score}" for eid, score in current_mastery.items()]) or "데이터 없음"
    remaining_str = "\n".join([f"- {e['id']}: {e['description']}" for e in remaining_info]) or "모든 엔티티를 마스터했습니다."

    system = TUTOR_PROMPT.format(
        concept_label=profile.current_concept_label,
        mastery_scores=mastery_str,
        remaining_entities=remaining_str,
        rag_context=rag_context,
    )

    full_messages = [{"role": "system", "content": system}] + _build_visible_messages(state)

    # 5. 모델 호출
    current_turn_index = len([t for t in state.visible_history if t.role == "user"])
    resp = call_openai_with_cost_log(
        client=_client,
        session_id=getattr(state, "session_id", "unknown"),
        turn_id=current_turn_index,
        agent="tutor",
        model="gpt-5.4", # Gemini 3 Flash가 gpt-5.4로 별칭되어 있을 수 있음
        request={
            "max_completion_tokens": 2048,
            "reasoning_effort": "low",
            "messages": full_messages,
            "response_format": {"type": "json_object"},
        }
    )

    raw = resp.choices[0].message.content
    try:
        data = json.loads(raw)
    except:
        data = {"student_facing_text": "이해를 돕기 위해 다시 설명해 드릴게요.", "evaluation": {}}

    sft = data.get("student_facing_text", "")
    if isinstance(sft, dict):
        student_facing_text = sft
    else:
        # Fallback for unexpected string output
        student_facing_text = {
            "tutor_talk": str(sft).strip(),
            "knowledge": "",
            "interactive_question": ""
        }
    evaluation = data.get("evaluation", {}) or {}
    updated_mastery_delta = evaluation.get("updated_mastery", {}) # {eid: score}
    misconception = evaluation.get("misconception")
    media_hint = evaluation.get("media_hint", "none")

    # 6. 진행률 및 마스터리 업데이트
    for eid, score in updated_mastery_delta.items():
        if eid in all_entity_ids:
            # 점수는 항상 증가하는 방향으로만 업데이트 (또는 최신 평가 유지)
            mastery_scores[eid] = max(mastery_scores.get(eid, 0.0), float(score))

    # 최종 진행률 계산
    if all_entity_ids:
        total_score = sum(mastery_scores.get(eid, 0.0) for eid in all_entity_ids)
        new_progress = (total_score / len(all_entity_ids)) * 100
        new_progress = min(new_progress, 100.0)
    else:
        # 엔티티가 없는 경우 - 턴당 5%씩 점진적 증가 (기존 10%보다 완만하게)
        new_progress = min(state.progress + 5.0, 100.0)

    # 7. 결과 구성
    updated_mastered_ids = [eid for eid, score in mastery_scores.items() if score >= 1.0]
    
    eval_record = EvalTurnRecord(
        turn_index=current_turn_index,
        score_delta=new_progress - state.progress,
        misconception=misconception,
        media_hint=media_hint,
    )

    usage = resp.usage
    telemetry_record = TelemetryRecord(
        turn_index=current_turn_index,
        model="gpt-5.4",
        prompt_tokens=getattr(usage, "prompt_tokens", 0),
        cached_tokens=getattr(resp, "cached_tokens", 0),
        completion_tokens=getattr(usage, "completion_tokens", 0),
        reasoning_tokens=getattr(resp, "reasoning_tokens", 0),
        total_tokens=getattr(usage, "total_tokens", 0),
        estimated_cost=getattr(resp, "estimated_cost", 0.0),
        latency_ms=getattr(resp, "latency_ms", 0),
    ) if usage else None

    result = {
        "tutor_response": student_facing_text,
        "rag_chunks": chunks,
        "eval_history": [eval_record],
        "progress": new_progress,
        "score_delta": new_progress - state.progress,
        "misconception": misconception,
        "media_hint": media_hint,
        "misconceptions": [misconception] if misconception else [],
        "concept_completed": new_progress >= 100.0,
        "concept_entities": concept_entities,
        "mastered_entities_in_turn": list(updated_mastery_delta.keys()),
        "profile": profile.model_copy(update={
            "mastered_entity_ids": updated_mastered_ids,
            "mastery_scores": mastery_scores
        })
    }
    if telemetry_record:
        result["telemetry_history"] = [telemetry_record]

    return result