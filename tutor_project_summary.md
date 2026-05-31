# AI Tutor: Multi-Agent Adaptive Learning Technical Specification

**AI Tutor**는 다중 에이전트 아키텍처와 GraphRAG 기술을 이용해 학습자의 의도를 분석하고, 최적화된 소크라테스식 문답(Socratic Method)을 생성하는 지능형 교육 플랫폼입니다. 본 문서는 시스템의 아키텍처, 데이터 레이어, 멀티 에이전트 워크플로우 및 운영 체계에 대한 상세 기술 명세를 다룹니다.

---

## 🎯 핵심 아키텍처 및 철학 (Architecture & Philosophy)

### 1. LangGraph 기반 멀티 에이전트 워크플로우
시스템은 **5개의 핵심 노드**로 구성된 유향 그래프를 통해 한 턴의 대화를 처리합니다.
- **orchestrator**: 사용자 발화 의도(7개 범주) 분류 및 리트리버/미디어 경로 결정.
- **tutor**: RAG 컨텍스트를 기반으로 개인화된 학습 응답(Socratic feedback) 생성.
- **media_agent**: 개념 이해를 돕기 위한 보조 시각 자료(다이어그램, 테이블, 이미지, 영상) 공급.
- **completion_check**: 학습 진행률이 임계치를 달성하면 Neo4j 상태를 업데이트하고 다음 추천 개념을 조회.
- **telemetry**: 모든 에이전트의 토큰 비용과 지연 시간을 합산하여 최종 리포트를 생성.

### 2. 하이브리드 지식 저장소 (Hybrid Storage Layer)
- **Neo4j (Graph DB)**: 
    - **Concept Node**: 과목/챕터 수준의 커리큘럼 계층 및 선행 학습 관계(`PREREQ_OF`) 관리.
    - **Entity Node**: 텍스트에서 추출된 세부 지식 개체. `[과목명]:[엔티티명]` 스코핑을 통해 도메인 간 충돌 방지.
- **ChromaDB (Vector DB)**: 세밀한 텍스트 청크 임베딩을 저장하여 의미론적 검색(RAG) 지원.
- **SQLite (Session DB)**: `TutorState` 객체를 실시간 직렬화하여 세션 이력 및 학습자 프로필 영구 보존.

---

## 🤖 멀티 에이전트 상세 명세 (5-Agent Intelligence)

### 1. Orchestrator Agent (지휘자)
- **모델**: GPT-5.4
- **역할**: 사용자 메시지의 의도(7개 카테고리)를 분석하여 세션의 흐름을 결정합니다.
- **동적 제어**: 질문의 성격에 따라 `retrieval_mode`(none/light/deep)를 조율하고, `media_gate`를 개방하여 시각적 보조 여부를 가이드합니다.

### 2. Tutor Agent (교육 전문가)
- **모델**: GPT-5.4
- **역할**: 학습자와의 1:1 소크라테스식 대화를 생성합니다.
- **교수 전략**: 지식을 직접 전달하기보다 힌트와 유도 질문을 통해 학습자가 스스로 정답에 도달하도록 유도하며, 점수가 낮은 엔티티(Mastery Score 0.0~1.0)를 우선적으로 다룹니다.

### 3. Media Agent (시각 보조 도구)
- **모델**: GPT-5.4
- **역할**: 텍스트로 설명하기 어려운 개념에 대해 멀티모달 콘텐츠를 공급합니다.
- **검색 로직**: 로컬 PDF 이미지 추출 → 전용 API 이미지 검색 → 교육용 영상 연동 → 다이어그램(Mermaid) 자동 생성 순의 폴백 전략을 사용합니다.

### 4. RAG Agent (정밀 지식 추출기)
- **모델**: GPT-4o
- **역할**: **지식 구축(Seeding) 단계**의 핵심 에이전트입니다.
- **특징**: 원천 문서(PDF/TXT)로부터 학술적 가치가 높은 엔티티와 그들 간의 기술적 관계(REQUIRES, PART_OF 등)를 정밀하게 추출하여 GraphRAG의 근간을 형성합니다.

### 5. Knowledge Agent (지식망 고도화기)
- **모델**: GPT-4o
- **역할**: **지식망 정제(Refinement) 단계**를 담당합니다.
- **특징**: 구축된 지식 그래프 내에서 서로 다른 도메인 간의 메커니즘 유사성이나 구조적 공통점(`RELATES_TO`)을 분석하여 학습자가 교차 학문적 통찰을 얻을 수 있도록 지식망을 고도화합니다.

---

## 📊 지식 데이터 시딩 및 운영 (Seeding & Operations)

### 1. 고성능 시딩 파이프라인 (`seed.py`)
- **병렬 처리**: 5개의 스레드를 동시 가동하고 배치 처리 기능을 통해 대규모 데이터를 고속 인덱싱합니다.
- **신뢰성**: `AUTO_RESUME` 및 `Retry` 로직을 통해 데이터 정합성을 유지하며, 시딩 전 전체 교과 계층(`seed_curriculum_skeleton`)을 선제 구축합니다.

### 2. 실시간 운영 가시성 (Observability)
- **통합 텔레메트리**: 채팅 응답마다 사용된 모델 정보, 토큰 상세(Cached/Reasoning 포함), 실시간 누적 비용($), 지연 시간을 리포트합니다.
- **검증 도구**: `inspect_knowledge.py`(추출 데이터 감사) 및 `test_rag.py`(검색 품질 테스트)를 통한 운영 지원.

---

## 📂 프로젝트 구조 (Project Structure)

```text
📦 Tutor
 ┣ 📂 backend                     # API 및 AI 로직 코어
 ┃ ┣ 📂 agents                    # orchestrator, tutor, rag_agent, knowledge_agent, media_agent
 ┃ ┣ 📂 core                      # 상태(state.py) 및 설정(config.py)
 ┃ ┣ 📂 graph                     # LangGraph 흐름(graph.py) 및 Neo4j 연동
 ┃ ┣ 📂 rag                       # 시딩(seed.py), 검색기, 검증 툴(inspect_knowledge.py)
 ┃ ┣ 📂 utils                     # 비용 계산기(cost_calculator.py) 및 로거
 ┃ ┣ 📜 main.py                   # FastAPI 엔드포인트 및 세션 초기화
 ┃ ┗ 📜 db.py                     # SQLite 세션 영속성 관리
 ┣ 📂 frontend                    # Next.js 클라이언트
 ┃ ┣ 📂 src/app                   # 화면 라우팅 및 레이아웃
 ┃ ┣ 📂 src/components/chat       # 리치 채팅 엔진 및 텍스트/미디어 렌더러
 ┃ ┗ 📂 src/components/panels     # ForceGraph2D 기반 지식 네트워크 시각화
 ┗ 📜 tutor_project_summary.md    # 프로젝트 전체 기술 명세 (본 문서)
```

---

## 🚀 시작하기 (Quick Start)

**1. 로컬 벡터 DB 가동**
```bash
cd backend
python -c "import os, uvicorn; os.environ.update({'IS_PERSISTENT':'True', 'PERSIST_DIR':'./chroma'}); uvicorn.run('chromadb.app:app', host='127.0.0.1', port=8001)"
```

**2. 지식 베이스 구축** (GraphRAG 적재)
```bash
cd backend
python -m rag.seed
```

**3. 전체 서비스 실행**
```bash
# Backend (FastAPI)
cd backend
python -m uvicorn main:app --reload

# Frontend (Next.js)
cd frontend
npm run dev
```

---
*본 문서는 2026-04-07 기준 실제 소스 코드와 시스템 아키텍처를 바탕으로 작성되었습니다.*