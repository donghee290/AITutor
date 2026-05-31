import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

from graph.knowledge_graph import KnowledgeGraph

def inspect_concept(concept_id: str):
    kg = KnowledgeGraph()
    try:
        concept = kg.get_concept(concept_id)
        if not concept:
            print(f"❌ 컨셉 '{concept_id}'을 찾을 수 없습니다.")
            return

        entities = kg.get_entities_for_concept(concept_id)
        
        print(f"\n" + "="*60)
        print(f"📖 지식 검사: {concept['label']} ({concept_id})")
        print(f"   상태: {concept['status']} | 진행률: {concept['progress']}%")
        print("="*60)
        
        if not entities:
            print("   추출된 엔티티가 없습니다.")
        else:
            print(f"   총 {len(entities)}개의 엔티티가 추출되었습니다:\n")
            # Scoped ID를 고려하여 폭 조절
            print(f"{'엔티티 ID':<30} | {'타입':<10} | {'설명'}")
            print("-" * 100)
            for ent in entities:
                eid = ent['id']
                etype = ent.get('type', 'N/A')
                desc = ent.get('description', '')
                if len(desc) > 50: desc = desc[:47] + "..."
                print(f"{eid:<30} | {etype:<10} | {desc}")
        print("="*60)

    finally:
        kg.close()

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python -m rag.inspect_knowledge [concept_id]")
        # 모든 컨셉 목록 출력
        kg = KnowledgeGraph()
        try:
            data = kg.get_full_graph()
            print("\n[사용 가능한 Concept ID 목록]")
            for node in data['nodes']:
                print(f"- {node['id']} ({node['label']})")
        finally:
            kg.close()
    else:
        # 모든 보조 인자를 하나로 합쳐서 일차적으로 조회
        raw_concept_id = " ".join(sys.argv[1:]).strip()
        
        kg = KnowledgeGraph()
        found_id = None
        try:
            # 1. 정확한 매칭 시도
            if kg.get_concept(raw_concept_id):
                found_id = raw_concept_id
            else:
                # 2. 쉼표나 공백이 무시되었을 가능성 고려 (PowerShell 등)
                sanitized_raw = raw_concept_id.replace(" ", "").replace(",", "")
                data = kg.get_full_graph()
                for node in data['nodes']:
                    if node.get('id'):
                        sanitized_node = node['id'].replace(" ", "").replace(",", "")
                        if sanitized_raw == sanitized_node:
                            found_id = node['id']
                            break
            
            if found_id:
                inspect_concept(found_id)
            else:
                print(f"❌ 컨셉 ID '{raw_concept_id}'를 찾을 수 없습니다.")
                print("입력 시 따옴표로 감싸거나(예: \"컨셉 ID\"), 기호와 공백을 확인해 주세요.")
        finally:
            kg.close()
