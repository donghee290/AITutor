import os
import logging
import sys
import time
from collections import defaultdict
from concurrent.futures import ThreadPoolExecutor, as_completed

# backend 폴더를 모듈 경로에 추가
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

from graph.knowledge_graph import KnowledgeGraph, EntityNode, ConceptNode
from rag.vector_db import add_documents
from agents.rag_agent import RAGAgent as KnowledgeAgent
import pypdf

# ── [배포용 설정] ────────────────────────────────────────────────────
WIPE_DATABASE = False   # 실행 전 DB 전체 삭제 여부
AUTO_RESUME = True      # 이미 데이터가 적재된 챕터는 자동으로 건너뛰기
MAX_THREADS = 5         # 동시 실행할 LLM 추출 스레드 수
BATCH_SIZE = 5          # LLM 한 번당 처리할 텍스트 청크 수
# ─────────────────────────────────────────────────────────────────────

logging.basicConfig(level=logging.INFO, format='[%(levelname)s] %(message)s')
logger = logging.getLogger(__name__)

def simple_chunker(text: str, chunk_size: int = 500, overlap: int = 50) -> list[str]:
    chunks = []
    i = 0
    while i < len(text):
        chunks.append(text[i : i + chunk_size])
        i += chunk_size - overlap
    return chunks

def process_batch(batch_chunks):
    """단일 배치를 RAGAgent(GPT-4o)로 처리하여 고품질 영문 지식을 추출합니다."""
    try:
        combined_text = "\n---\n".join(batch_chunks)
        result = KnowledgeAgent.extract_entities_and_relations(combined_text)
        return result.get("entities", []), result.get("edges", [])
    except Exception as e:
        logger.error(f"    [LLM ERROR] Batch fail: {e}")
        return [], []

def run_with_retry(func, *args, **kwargs):
    """네트워크 또는 DB 연결 오류 시 재시도 수행"""
    retries = 3
    delay = 5
    for i in range(retries):
        try:
            return func(*args, **kwargs)
        except Exception as e:
            if i == retries - 1: raise e
            logger.warning(f"⚠️  [Retry {i+1}] Task failed: {e}. Retrying in {delay}s...")
            time.sleep(delay)

def seed_curriculum_skeleton(kg: KnowledgeGraph, topics_file: str):
    """topics.txt를 기반으로 과목-챕터 간의 Prerequisite 계층 구조를 먼저 구축합니다."""
    course_map = defaultdict(list)
    with open(topics_file, "r", encoding="utf-8") as f:
        for line in f:
            if not line.strip() or line.startswith("#"): continue
            parts = line.strip().split("|")
            if len(parts) >= 3:
                c_name, ch_name = parts[1].strip(), parts[2].strip()
                try: seq = int(parts[3].strip())
                except: seq = len(course_map[c_name]) + 1
                course_map[c_name].append((seq, ch_name))
    
    for course_name, chapters in course_map.items():
        # 과목 노드 (Level 1)
        run_with_retry(kg.upsert_concept, ConceptNode(id=course_name, label=course_name, level=1, domain=course_name))
        prev_id = course_name
        for seq, ch in sorted(chapters, key=lambda x: x[0]):
            ch_id = KnowledgeGraph.generate_concept_id(course_name, seq, ch)
            # 챕터 노드 (Level 2)
            run_with_retry(kg.upsert_concept, ConceptNode(id=ch_id, label=ch, level=2, domain=course_name))
            run_with_retry(kg.add_edge, prev_id, ch_id, rel_type="PREREQ_OF")
            prev_id = ch_id

def seed_knowledge_base():
    kg = KnowledgeGraph()
    
    base_dir = os.path.dirname(os.path.dirname(__file__))
    data_dir = os.path.join(base_dir, "data")
    topics_file = os.path.join(data_dir, "topics.txt")

    # ── 0단계: 초기화 및 스키마 설정 ──────────────────────────────────
    if WIPE_DATABASE:
        logger.info("🧹 [Stage 0-1] Wiping entire database...")
        kg.wipe_db()
    
    logger.info("🏗️ [Stage 0-2] Initializing schema and curriculum skeleton...")
    kg.init_schema()
    seed_curriculum_skeleton(kg, topics_file)

    with open(topics_file, "r", encoding="utf-8") as f:
        lines = f.readlines()

    total_entities = 0
    domain_current_chunk_idx = defaultdict(int)

    # ── 1단계: 정밀 지식 추출 및 적재 ─────────────────────────────────
    for line in lines:
        line = line.strip()
        if not line or line.startswith("#"): continue
        parts = line.split("|")
        if len(parts) >= 3:
            filename = parts[0].strip()
            course_name = parts[1].strip()
            chapter_name = parts[2].strip()
            try: seq = int(parts[3].strip()) if len(parts) >= 4 else 1
            except: seq = 1

            chapter_concept_id = KnowledgeGraph.generate_concept_id(course_name, seq, chapter_name)
            
            # [이어하기 로직] 이미 해당 챕터에 엔티티가 존재하면 건너뜀
            if AUTO_RESUME and not WIPE_DATABASE:
                existing = kg.get_entities_for_concept(chapter_concept_id)
                if existing:
                    logger.info(f"⏭️  Skipping (Already seeded): {chapter_name}")
                    continue

            file_path = os.path.join(data_dir, filename)
            if not os.path.exists(file_path):
                file_path = os.path.join(data_dir, "pdfs", filename)
            if not os.path.exists(file_path):
                logger.warning(f"⚠️  File not found, skipping: {filename}")
                continue

            logger.info(f"📄 Processing: {filename} ({course_name} - {chapter_name})")

            text_data = ""
            try:
                ext = filename.lower().split('.')[-1]
                if ext == "pdf":
                    reader = pypdf.PdfReader(file_path)
                    text_data = "\n".join(page.extract_text() for page in reader.pages if page.extract_text())
                elif ext in ["txt", "md"]:
                    with open(file_path, "r", encoding="utf-8") as f2: text_data = f2.read()
            except Exception as e:
                logger.error(f"❌ Failed to read {filename}: {e}")
                continue
            
            if not text_data.strip(): continue

            chunks = simple_chunker(text_data)
            prefix = f"[Course: {course_name} / Chapter: {chapter_name}]\n"
            enriched_chunks = [prefix + c for c in chunks]
            
            start_idx = domain_current_chunk_idx[course_name]
            chunk_ids = [f"{course_name}_{start_idx + i}" for i in range(len(enriched_chunks))]
            domain_current_chunk_idx[course_name] += len(enriched_chunks)

            # ChromaDB 적재 (벡터 검색용)
            run_with_retry(add_documents, enriched_chunks, chapter_concept_id, chunk_ids)

            # Multi-threading 기반 LLM 지식 추출 (고품질 영문화)
            futures = []
            with ThreadPoolExecutor(max_workers=MAX_THREADS) as executor:
                for i in range(0, len(chunks), BATCH_SIZE):
                    batch_chunks = chunks[i : i + BATCH_SIZE]
                    futures.append(executor.submit(process_batch, batch_chunks))
                
                for future in as_completed(futures):
                    entities, edges = future.result()
                    source_chunk_id = f"{course_name}_batch"
                    
                    for ent in entities:
                        ent_name = ent.get("id", "").strip()
                        if not ent_name: continue
                        scoped_id = f"{course_name}:{ent_name}"
                        run_with_retry(kg.upsert_entity, EntityNode(
                            id=scoped_id,
                            entity_type=ent.get("type", "Concept"),
                            description=ent.get("description", ""),
                            domain=course_name,
                            source_chunk_id=source_chunk_id,
                        ))
                        run_with_retry(kg.link_entity_to_concept, scoped_id, chapter_concept_id)
                        total_entities += 1

                    for edge in edges:
                        f_name = edge.get("from", "").strip()
                        t_name = edge.get("to", "").strip()
                        if f_name and t_name:
                            run_with_retry(kg.add_entity_edge, 
                                f"{course_name}:{f_name}",
                                f"{course_name}:{t_name}",
                                rel_type=edge.get("type", "RELATES_TO"),
                                reason=edge.get("reason", "")
                            )

    kg.close()
    logger.info(f"\n✨ Seeding Process Completed Successfully!")
    logger.info(f"✅ Total Entities Synced: {total_entities}")

if __name__ == "__main__":
    seed_knowledge_base()