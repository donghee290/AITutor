from __future__ import annotations

from dataclasses import dataclass, field
from neo4j import GraphDatabase
from core.config import get_settings

_settings = get_settings()


@dataclass
class ConceptNode:
    id: str
    label: str
    level: int                        # 1=기초 2=중급 3=심화
    domain: str = "general"
    rag_chunk_ids: list[str] = field(default_factory=list)
    status: str = "not_started"       # not_started | in_progress | completed
    progress: float = 0.0


@dataclass
class EntityNode:
    """텍스트에서 추출된 세부 지식 개체 (GraphRAG용)"""
    id: str                           # 고유 식별자 (엔티티명)
    entity_type: str = "Concept"      # Concept | Procedure | Tool
    description: str = ""
    domain: str = "general"
    source_chunk_id: str = ""         # 이 엔티티를 추출해낸 청크 ID


class KnowledgeGraph:
    def __init__(self):
        self._driver = GraphDatabase.driver(
            _settings.neo4j_uri,
            auth=(_settings.neo4j_user, _settings.neo4j_password),
        )

    @staticmethod
    def generate_concept_id(course_name: str, seq: int, chapter_name: str) -> str:
        """KnowledgeGraph 전반에서 사용할 일관된 컨셉 ID 생성 로직 (제한 해제)"""
        return f"{course_name}_ch{seq}_{chapter_name}"

    def close(self):
        self._driver.close()

    # ── 스키마 초기화 ───────────────────────────────────────────────────
    def wipe_db(self):
        with self._driver.session() as s:
            s.run("MATCH (n) DETACH DELETE n")

    def init_schema(self):
        with self._driver.session() as s:
            s.run("""
                CREATE CONSTRAINT concept_id IF NOT EXISTS
                FOR (c:Concept) REQUIRE c.id IS UNIQUE
            """)
            s.run("""
                CREATE CONSTRAINT entity_id IF NOT EXISTS
                FOR (e:Entity) REQUIRE e.id IS UNIQUE
            """)

    # ── Concept 노드 CRUD ────────────────────────────────────────────
    def upsert_concept(self, c: ConceptNode):
        with self._driver.session() as s:
            s.run("""
                MERGE (c:Concept {id: $id})
                SET c.label         = $label,
                    c.level         = $level,
                    c.domain        = $domain,
                    c.rag_chunk_ids = $rag_chunk_ids,
                    c.status        = $status,
                    c.progress      = $progress
            """,
            id=c.id,
            label=c.label,
            level=c.level,
            domain=c.domain,
            rag_chunk_ids=c.rag_chunk_ids,
            status=c.status,
            progress=c.progress)

    def add_edge(
        self,
        from_id: str,
        to_id: str,
        rel_type: str = "PREREQ_OF",
        weight: float = 1.0,
        reason: str | None = None,
        similarity_type: str | None = None,
    ):
        """
        관계 엣지 생성/갱신
        - PREREQ_OF: 기본 선형 선행 관계
        - RELATES_TO: cross-domain 유사성 관계
        """
        with self._driver.session() as s:
            s.run(f"""
                MATCH (a:Concept {{id:$f}}), (b:Concept {{id:$t}})
                MERGE (a)-[r:{rel_type}]->(b)
                SET r.weight = $w,
                    r.reason = $reason,
                    r.similarity_type = $stype
            """,
            f=from_id,
            t=to_id,
            w=weight,
            reason=reason,
            stype=similarity_type)

    # ── Entity 노드 CRUD (GraphRAG) ──────────────────────────────────
    def upsert_entity(self, e: EntityNode):
        """텍스트에서 추출된 세부 지식 엔티티를 Neo4j에 삽입/갱신"""
        with self._driver.session() as s:
            s.run("""
                MERGE (e:Entity {id: $id})
                SET e.entity_type     = $entity_type,
                    e.description     = $description,
                    e.domain          = $domain,
                    e.source_chunk_id = $source_chunk_id
            """,
            id=e.id,
            entity_type=e.entity_type,
            description=e.description,
            domain=e.domain,
            source_chunk_id=e.source_chunk_id)

    def add_entity_edge(
        self,
        from_id: str,
        to_id: str,
        rel_type: str = "RELATES_TO",
        reason: str | None = None,
    ):
        """Entity 간 관계 엣지 생성"""
        with self._driver.session() as s:
            s.run(f"""
                MATCH (a:Entity {{id:$f}}), (b:Entity {{id:$t}})
                MERGE (a)-[r:{rel_type}]->(b)
                SET r.reason = $reason
            """,
            f=from_id,
            t=to_id,
            reason=reason)

    def link_entity_to_concept(self, entity_id: str, concept_id: str):
        """Entity를 상위 Concept 노드에 BELONGS_TO 관계로 연결"""
        with self._driver.session() as s:
            s.run("""
                MATCH (e:Entity {id: $eid}), (c:Concept {id: $cid})
                MERGE (e)-[:BELONGS_TO]->(c)
            """, eid=entity_id, cid=concept_id)

    def get_entities_for_concept(self, concept_id: str) -> list[dict]:
        """특정 Concept에 속한 모든 Entity 목록 조회"""
        with self._driver.session() as s:
            result = s.run("""
                MATCH (e:Entity)-[:BELONGS_TO]->(c:Concept {id: $cid})
                RETURN e.id AS id,
                       e.entity_type AS type,
                       e.description AS description
            """, cid=concept_id)
            return [dict(row) for row in result]

    # ── 진행률 갱신 ─────────────────────────────────────────────────────
    def update_progress(self, concept_id: str, progress: float):
        status = (
            "completed"   if progress >= 100 else
            "in_progress" if progress > 0    else
            "not_started"
        )
        with self._driver.session() as s:
            s.run("""
                MATCH (c:Concept {id:$id})
                SET c.progress = $p, c.status = $s
            """, id=concept_id, p=round(progress, 1), s=status)
        return status

    # ── 다음 컨셉 추천 ──────────────────────────────────────────────────
    def get_next_recommendations(self, concept_id: str) -> list[dict]:
        with self._driver.session() as s:
            result = s.run("""
                MATCH (cur:Concept {id:$id})-[r:RECOMMENDS_NEXT]->(nxt:Concept)
                WHERE nxt.status <> 'completed'
                RETURN nxt.id    AS id,
                       nxt.label AS label,
                       nxt.level AS level,
                       coalesce(r.weight, 1.0) AS weight,
                       r.reason AS reason,
                       r.similarity_type AS similarity_type
                ORDER BY r.weight DESC
            """, id=concept_id)
            return [dict(row) for row in result]

    # ── 전체 그래프 조회 (스코핑 적용) ────────────────────────────
    def get_full_graph(self, domain: str = None) -> dict:
        with self._driver.session() as s:
            if not domain:
                nodes_res = s.run("""
                    MATCH (c:Concept)
                    RETURN c.id AS id,
                           c.label AS label,
                           c.level AS level,
                           c.status AS status,
                           c.progress AS progress,
                           coalesce(c.domain, 'general') AS domain
                """)
                edges_res = s.run("""
                    MATCH (a:Concept)-[r]->(b:Concept)
                    RETURN a.id AS source,
                           b.id AS target,
                           type(r) AS type,
                           coalesce(r.weight, 1.0) AS weight,
                           r.reason AS reason,
                           r.similarity_type AS similarity_type
                """)
            else:
                nodes_res = s.run("""
                    MATCH (n:Concept {domain: $domain})
                    OPTIONAL MATCH (n)-[r]-(m:Concept)
                    WITH collect(n) + collect(m) AS all_nodes
                    UNWIND all_nodes AS c
                    WITH DISTINCT c
                    WHERE c IS NOT NULL
                    RETURN c.id AS id,
                           c.label AS label,
                           c.level AS level,
                           c.status AS status,
                           c.progress AS progress,
                           coalesce(c.domain, 'general') AS domain
                """, domain=domain)

                edges_res = s.run("""
                    MATCH (a:Concept)-[r]->(b:Concept)
                    WHERE (a.domain = $domain OR b.domain = $domain)
                    RETURN a.id AS source,
                           b.id AS target,
                           type(r) AS type,
                           coalesce(r.weight, 1.0) AS weight,
                           r.reason AS reason,
                           r.similarity_type AS similarity_type
                """, domain=domain)

            return {
                "nodes": [dict(row) for row in nodes_res],
                "edges": [dict(row) for row in edges_res],
            }

    # ── 개념 상세 조회 ──────────────────────────────────────────────────
    def get_concept(self, concept_id: str) -> dict | None:
        with self._driver.session() as s:
            result = s.run("""
                MATCH (c:Concept {id:$id})
                RETURN c.id AS id,
                       c.label AS label,
                       c.level AS level,
                       c.status AS status,
                       c.progress AS progress,
                       coalesce(c.domain, 'general') AS domain,
                       coalesce(c.rag_chunk_ids, []) AS rag_chunk_ids
            """, id=concept_id)
            row = result.single()
            return dict(row) if row else None


# ── 초기 데이터 시딩 (GraphRAG 통합) ────────────────────────────────────
def seed_graph(kg: KnowledgeGraph, wipe_first: bool = True):
    import os
    from collections import defaultdict

    if wipe_first:
        kg.wipe_db()
    kg.init_schema()

    base_dir = os.path.dirname(os.path.dirname(__file__))
    topics_file = os.path.join(base_dir, "data", "topics.txt")

    course_map = defaultdict(list)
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

    if not course_map:
        return

    node_mapping = []

    # 1. Concept 노드 생성
    for course_name, chapters in course_map.items():
        # 루트 노드
        kg.upsert_concept(
            ConceptNode(
                id=course_name,
                label=course_name,
                level=1,
                domain=course_name,
            )
        )
        node_mapping.append({
            "idx": len(node_mapping),
            "id": course_name,
            "label": course_name,
            "domain": course_name,
        })

        # 챕터 노드
        sorted_chapters = sorted(chapters, key=lambda x: x[0])
        for seq, chapter in sorted_chapters:
            chapter_id = KnowledgeGraph.generate_concept_id(course_name, seq, chapter)
            kg.upsert_concept(
                ConceptNode(
                    id=chapter_id,
                    label=chapter,
                    level=2,
                    domain=course_name,
                )
            )
            node_mapping.append({
                "idx": len(node_mapping),
                "id": chapter_id,
                "label": f"[{course_name}] {chapter}",
                "domain": course_name,
            })

    # 2. 기계적 선형 엣지(PREREQ_OF) 구축
    for course_name, chapters in course_map.items():
        sorted_chapters = sorted(chapters, key=lambda x: x[0])
        prev_id = course_name

        for seq, chapter in sorted_chapters:
            chapter_id = f"{course_name}_ch{seq}_{chapter[:5]}"
            kg.add_edge(
                prev_id,
                chapter_id,
                rel_type="PREREQ_OF",
                weight=1.0,
            )
            prev_id = chapter_id

    # 3. 전역 교차 융합 엣지(RELATES_TO) 구축
    from agents.knowledge_agent import KnowledgeAgent

    cross_edges = KnowledgeAgent.run_cross_domain_mapping(node_mapping)

    for edge in cross_edges:
        s_idx = edge.get("source")
        t_idx = edge.get("target")
        rel = edge.get("type", "RELATES_TO")

        if (
            s_idx is not None
            and t_idx is not None
            and isinstance(s_idx, int)
            and isinstance(t_idx, int)
            and 0 <= s_idx < len(node_mapping)
            and 0 <= t_idx < len(node_mapping)
        ):
            kg.add_edge(
                node_mapping[s_idx]["id"],
                node_mapping[t_idx]["id"],
                rel_type=rel,
                weight=float(edge.get("confidence", 1.0)),
                reason=edge.get("reason"),
                similarity_type=edge.get("similarity_type"),
            )