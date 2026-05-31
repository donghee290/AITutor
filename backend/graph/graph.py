from __future__ import annotations

from langgraph.graph import StateGraph, START, END

from core.state import TutorState, VisibleTurnRecord
from agents.orchestrator_agent import orchestrator_node
from agents.tutor_agent import tutor_node
from agents.media_agent import media_agent_node
from graph.knowledge_graph import KnowledgeGraph


def completion_check_node(state: TutorState) -> dict:
    """진행률 임계치 달성 시 Neo4j 업데이트 + 다음 추천 조회"""
    if isinstance(state, dict):
        state = TutorState(**state)

    if not state.concept_completed:
        return {"next_concept_ids": []}

    kg = KnowledgeGraph()
    try:
        kg.update_progress(state.profile.current_concept_id, state.progress)
        next_concepts = kg.get_next_recommendations(state.profile.current_concept_id)
    finally:
        kg.close()

    return {
        "next_concept_ids": [c["id"] for c in next_concepts],
    }


def _route_media(state: TutorState) -> str:
    """
    Media Agent 실행 여부 결정
    - media_gate: Orchestrator가 연 문
    - needs_media: Media Agent가 최종 판단 후 채우는 값이므로
      여기서는 gate만 먼저 보고 Media Agent를 태우는 구조로 간다.
    """
    if isinstance(state, dict):
        state = TutorState(**state)

    return "media_agent" if state.media_gate else "completion_check"


from utils.cost_calculator import generate_telemetry_markdown


def telemetry_node(state: TutorState) -> dict:
    """
    이번 턴에 참여한 모든 에이전트의 텔레메트리를 합산하여
    최종 튜터 응답 하단에 비용 보고서를 부착하고 히스토리에 기록합니다.
    """
    if isinstance(state, dict):
        state = TutorState(**state)

    # 이번 턴의 인덱스 (사용자 메시지 개수 기준)
    current_turn_index = len([t for t in state.visible_history if t.role == "user"])
    
    # 이번 턴에 생성된 텔레메트리들만 필터링
    current_telemetry = [
        t for t in state.telemetry_history 
        if t.turn_index == current_turn_index
    ]
    
    # 리포트 생성 (데이터가 없으면 빈 문자열)
    report = generate_telemetry_markdown(current_telemetry) if current_telemetry else ""
    
    import json
    tutor_resp = state.tutor_response
    
    if isinstance(tutor_resp, dict):
        # Structured JSON response
        # We can add telemetry report to the interactive_question or keep it separate
        # The frontend will look for "telemetry" field
        tutor_resp["telemetry"] = report
        updated_response = json.dumps(tutor_resp, ensure_ascii=False)
    else:
        # Legacy plain text response
        updated_response = str(tutor_resp) + report
    
    # [중요] tutor_node 대신 여기서 최종 assistant 메시지를 1회만 추가함
    assistant_turn = VisibleTurnRecord(role="assistant", content=updated_response)

    return {
        "tutor_response": updated_response,
        "visible_history": [assistant_turn], # Annotated list: adds this single turn
    }


def build_graph():
    g = StateGraph(TutorState)

    g.add_node("orchestrator", orchestrator_node)
    g.add_node("tutor", tutor_node)
    g.add_node("media_agent", media_agent_node)
    g.add_node("completion_check", completion_check_node)
    g.add_node("telemetry", telemetry_node)

    # 실행 흐름
    g.add_edge(START, "orchestrator")
    g.add_edge("orchestrator", "tutor")
    g.add_conditional_edges(
        "tutor",
        _route_media,
        {
            "media_agent": "media_agent",
            "completion_check": "completion_check",
        },
    )
    g.add_edge("media_agent", "telemetry")
    g.add_edge("completion_check", "telemetry")
    g.add_edge("telemetry", END)

    return g.compile()


tutor_graph = build_graph()