import json
from openai import OpenAI
from core.config import get_settings
from utils.cost_calculator import call_openai_with_cost_log

_settings = get_settings()
_client = OpenAI(api_key=_settings.openai_api_key)


KNOWLEDGE_PROMPT = """서로 다른 도메인 간 의미 있는 RELATES_TO 엣지만 생성하라.

[규칙]
1. 동일 도메인 연결 금지
2. PREREQ 관계 금지
3. 억지 연결 금지
4. 다음 기준 중 하나 충족 시 연결:
   - 동일 메커니즘
   - 유사 구조
   - 동일 문제 해결 방식
5. 연결 수 최소화 (가장 중요한 것만)

[출력]
JSON:
{
  "edges": [
    {
      "source": 0,
      "target": 1,
      "type": "RELATES_TO",
      "reason": "...",
      "similarity_type": "mechanism|structure|function",
      "confidence": 0.8
    }
  ]
}
"""


ENTITY_EXTRACT_PROMPT = """텍스트에서 지식 그래프용 엔티티와 관계를 추출하라.

[규칙]
1. 핵심 개념/이론/알고리즘만 추출
2. 일반 단어 금지 ("방법", "개요")
3. 동일 의미는 하나로 통합 (동의어 금지)
4. type: Concept | Procedure | Tool
5. relation: REQUIRES | RELATES_TO | PART_OF

[출력]
JSON:
{
  "entities": [{"id": "...", "type": "Concept", "description": "..."}],
  "edges": [{"source": "...", "target": "...", "type": "REQUIRES", "reason": "..."}]
}
"""

class KnowledgeAgent:
    """텍스트 기반 엔티티 추출, 도메인 연결 등 통합 지식 처리 에이전트"""

    @staticmethod
    def extract_entities_and_relations(text: str, **kwargs) -> dict:
        """단일 텍스트 청크에서 엔티티와 관계를 추출합니다 (GraphRAG용). 고품질 추출을 위해 gpt-4o를 사용합니다."""
        if not text.strip():
            return {"entities": [], "edges": []}
            
        try:
            resp = call_openai_with_cost_log(
                client=_client,
                session_id=kwargs.get("session_id", "system_graph"),
                turn_id=kwargs.get("turn_id", "extraction"),
                agent="knowledge:extraction",
                model="gpt-4o",
                request={
                    "messages": [
                        {"role": "system", "content": ENTITY_EXTRACT_PROMPT},
                        {"role": "user", "content": f"[분석할 텍스트]\n{text}"},
                    ],
                    "max_completion_tokens": 2048,
                }
            )
            raw = resp.choices[0].message.content.strip()
            if raw.startswith("```json"):
                raw = raw[7:]
            elif raw.startswith("```"):
                raw = raw[3:]
            if raw.endswith("```"):
                raw = raw[:-3]
            raw = raw.strip()
            
            data = json.loads(raw)
            return {
                "entities": data.get("entities", []),
                "edges": data.get("edges", [])
            }
        except Exception as e:
            print(f"Entity Extraction Failed: {e}")
            return {"entities": [], "edges": []}


    @staticmethod
    def _postprocess_edges(edges: list[dict], node_mapping: list[dict]) -> list[dict]:
        idx_to_domain = {
            n["idx"]: n.get("domain", "general")
            for n in node_mapping
        }

        cleaned = []
        seen = set()

        for edge in edges:
            try:
                source = edge["source"]
                target = edge["target"]
                edge_type = edge.get("type", "RELATES_TO")
                reason = edge.get("reason", "").strip()
                similarity_type = edge.get("similarity_type", "abstraction")
                confidence = float(edge.get("confidence", 0.0))
            except Exception:
                continue

            # self-loop 제거
            if source == target:
                continue

            # 동일 도메인 제거
            if idx_to_domain.get(source) == idx_to_domain.get(target):
                continue

            if edge_type != "RELATES_TO":
                continue

            if confidence < 0.60:
                continue

            pair = tuple(sorted((source, target)))
            if pair in seen:
                continue
            seen.add(pair)

            cleaned.append({
                "source": source,
                "target": target,
                "type": "RELATES_TO",
                "reason": reason,
                "similarity_type": similarity_type,
                "confidence": confidence,
            })

        cleaned.sort(key=lambda x: x["confidence"], reverse=True)
        return cleaned[:25]

    @staticmethod
    def run_cross_domain_mapping(node_mapping: list[dict], **kwargs) -> list[dict]:
        """기존 graph_agent.py의 매핑 기능 흡수"""
        if not node_mapping:
            return []

        nodes_text = "\n".join(
            f"{n['idx']}: {n['label']} (Domain: {n.get('domain', 'general')})"
            for n in node_mapping
        )

        prompt = f"[노드 리스트]\n{nodes_text}"

        try:
            resp = call_openai_with_cost_log(
                client=_client,
                session_id=kwargs.get("session_id", "system_graph"),
                turn_id=kwargs.get("turn_id", "mapping"),
                agent="knowledge:mapping",
                model="gpt-4o",
                request={
                    "messages": [
                        {"role": "system", "content": KNOWLEDGE_PROMPT},
                        {"role": "user", "content": prompt},
                    ],
                    "max_completion_tokens": 8192,
                }
            )
            raw = resp.choices[0].message.content.strip()
            if raw.startswith("```json"):
                raw = raw[7:]
            elif raw.startswith("```"):
                raw = raw[3:]
            if raw.endswith("```"):
                raw = raw[:-3]
            raw = raw.strip()
            data = json.loads(raw)
            edges = data.get("edges", [])
            return KnowledgeAgent._postprocess_edges(edges, node_mapping)

        except Exception as e:
            print(f"KnowledgeAgent Mapping Failed: {e}")
            try:
                print(f"RAW DUMP: {raw!r}")
            except:
                pass
            return []
