import json
from openai import OpenAI
from core.config import get_settings
from utils.cost_calculator import call_openai_with_cost_log

_settings = get_settings()
_client = OpenAI(api_key=_settings.openai_api_key)

RAG_PROMPT = """Extract core entities and their relationships for a knowledge graph from the given text.

[RULES]
1. Extract only core concepts, theories, and algorithms.
2. NO generic words (e.g., "Method", "Overview").
3. Merge identical meanings into one (NO synonyms).
4. All descriptions MUST be written in ENGLISH.
5. type: Concept | Procedure | Tool
6. relation: REQUIRES | RELATES_TO | PART_OF

[OUTPUT]
JSON format:
{
  "entities": [{"id": "...", "type": "Concept", "description": "English explanation..."}],
  "edges": [{"source": "...", "target": "...", "type": "REQUIRES", "reason": "Explanation in English..."}]
}
"""

class RAGAgent:
    """RAG 시딩 및 지식 추출 전용 에이전트"""

    @staticmethod
    def extract_entities_and_relations(text: str, **kwargs) -> dict:
        if not text.strip():
            return {"entities": [], "edges": []}
            
        try:
            # 비용 계산 및 텔레메트리를 포함한 gpt-4o 고품질 추출
            resp = call_openai_with_cost_log(
                client=_client,
                session_id=kwargs.get("session_id", "system_rag"),
                turn_id=kwargs.get("turn_id", "seeding"),
                agent="rag:extraction",
                model="gpt-4o",
                request={
                    "messages": [
                        {"role": "system", "content": RAG_PROMPT},
                        {"role": "user", "content": f"[분석할 텍스트]\n{text}"},
                    ],
                    "response_format": { "type": "json_object" }
                }
            )
            raw = resp.choices[0].message.content.strip()
            data = json.loads(raw)
            return {
                "entities": data.get("entities", []),
                "edges": data.get("edges", [])
            }
        except Exception as e:
            print(f"RAG Extraction Failed: {e}")
            return {"entities": [], "edges": []}
