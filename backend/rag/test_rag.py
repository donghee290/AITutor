import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

from rag.retriever import retrieve

def test_rag(query: str, concept_id: str, k: int = 4):
    print(f"\n🔍 RAG 검색 테스트: '{query}' (Concept: {concept_id})")
    print("="*60)
    
    chunks = retrieve(query, concept_id, k=k)
    
    if not chunks:
        print("❌ 검색된 조각이 없습니다.")
    else:
        for i, chunk in enumerate(chunks):
            print(f"📄 Chunk {i+1}:\n")
            print(chunk)
            print("-" * 60)
            
    print(f"✅ 총 {len(chunks)}개의 조각을 반환했습니다.\n")

if __name__ == "__main__":
    if len(sys.argv) < 3:
        print("Usage: python -m rag.test_rag \"검색어\" concept_id [k]")
    else:
        q = sys.argv[1]
        cid = sys.argv[2]
        k = int(sys.argv[3]) if len(sys.argv) > 3 else 4
        test_rag(q, cid, k)
