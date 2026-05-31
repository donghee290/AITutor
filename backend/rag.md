### 지식 추출 결과 및 RAG 검증

엔티티 단위의 학습 관리가 원활하게 작동하는지 직접 테스트할 수 있도록 API 확장 및 검증용 스크립트 추가함

---

### 🚀 최신 현안: GraphRAG 전수 복구 완료 (19:43)
- **복구 범위**: 61개 전체 챕터 지식 적재 완료 (2,805개 정밀 영문 엔티티)
- **데이터 표준**: 
  - `agents/rag_agent.py`를 통한 **고품질 영문 공식 추출** (GPT-4o 기반)
  - `[과목명]:[엔티티명]` 스코핑을 통한 타 도메인 간 중복 방지
- **운영 안정성**: `rag/seed.py`에 자동 이어하기(`AUTO_RESUME`) 및 재시도 로직 탑재

---

#### 1. API를 통한 엔티티 조회

이제 기존의 그래프 상세 조회 엔드포인트에서 해당 챕터에 속한 모든 상세 엔티티 목록을 함께 확인할 수 있습니다.

- Endpoint: `GET /graph/{concept_id}`
- 응답 예시:

```json
{
  "id": "뇌과학의이해_ch4_대뇌피질",
  "label": "대뇌피질",
  "status": "not_started",
  "progress": 0.0,
"entities": [
    {
      "id": "뇌과학의이해:Primary Motor Cortex",
      "type": "Concept",
      "description": "A brain region that is critical for the planning, control, and execution of voluntary movements."
    },
    {
      "id": "뇌과학의이해:Frontal Lobe",
      "type": "Concept",
      "description": "The largest of the four major lobes of the cerebral cortex in the mammalian brain, responsible for executive functions."
    }
  ]
}
```

#### 2. 터미널을 통한 지식 검사 도구(`inspect_knowledge.py`)

Neo4j 지식 그래프를 직접 조회하여 특정 컨셉에 어떤 엔티티들이 추출되었는지 한눈에 확인할 수 있습니다.

- 주요 기능: 추출된 엔티티 개수, 각 엔티티의 ID, 타입, 1줄 설명, 그리고 연결된 추천 학습 노드를 표시합니다. 매개변수 없이 실행하면 전체 컨셉 목록을 보여줍니다.
- 실행 방법:

```bash
#특정 컨셉의 엔티티 조회
python -m rag.inspect_knowledge [컨셉_ID]

#예시
python -m rag.inspect_knowledge 뇌과학의이해_ch4_대뇌피질
```

#### 3. RAG 검색 품질 테스트 도구 (`test_rag.py`)

벡터 DB를 직접 검색하여 실제 튜터가 어떤 문맥 정보를 가져오는지 테스트해볼 수 있습니다.

- 주요 기능: 주어진 질문에 대해 리트리버가 찾아낸 Top-K 텍스트 청크 원문을 출력하여 RAG의 정확도를 검증할 수 있습니다.
- 실행 방법:

```bash
python -m rag.test_rag "검색할 질문" [컨셉_ID]

#예시
python -m rag.test_rag "대뇌 피질의 층 구조" 뇌과학의이해_ch4_대뇌피질
```