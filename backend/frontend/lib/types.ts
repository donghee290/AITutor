// ── 백엔드 API 스키마와 1:1 대응하는 타입 정의 ──────────────────────────

// GET /topics
export interface Chapter {
  id: string
  name: string
  entities: string[]
}

export interface Topic {
  documentId: string
  topicName: string
  chapters: Chapter[]
}

// GET /sessions
export interface SessionListItem {
  id: string
  title: string
  concept_id: string
  topic_name: string
  created_at: number   // Unix timestamp (float)
  progress: number     // 0.0 ~ 1.0
}

// POST /session/start
export interface StartSessionRequest {
  level?: 'beginner' | 'intermediate' | 'advanced'
  age_group?: 'child' | 'teen' | 'adult' | 'senior'
  difficulty?: 'easy' | 'normal' | 'hard'
  concept_id: string
  concept_label: string
  completed_concept_ids?: string[]
  mastered_entity_ids?: string[]
}

export interface StartSessionResponse {
  session_id: string
  title: string
  concept_id: string
  concept_label: string
}

// GET /session/{id}
export interface MediaPayload {
  type: 'diagram' | 'table' | 'image' | 'video' | 'none'
  content: string
  source_name: string | null
  source_url: string | null
  query: string | null
}

export interface HistoryTurn {
  role: 'user' | 'tutor'
  content: string
  media?: MediaPayload
}

export interface SessionStatusResponse {
  title: string
  history: HistoryTurn[]
  progress: number
  concept_completed: boolean
  mastery_scores: Record<string, number>
}

// POST /chat
export interface ChatRequest {
  session_id: string
  message: string
}

export interface ChatResponse {
  tutor_response: string
  progress: number
  concept_completed: boolean
  next_concept_ids: string[]
  media: MediaPayload | null
  mastery_scores: Record<string, number>
}

// GET /graph
export interface GraphNode {
  id: string
  label: string
  type: string
  progress?: number
}

export interface GraphEdge {
  source: string
  target: string
  type: string
}

export interface GraphData {
  nodes: GraphNode[]
  edges: GraphEdge[]
}

// ── UI 전용 메시지 타입 ──────────────────────────────────────────────────

export type MessageRole = 'user' | 'tutor' | 'system'

export interface UIMessage {
  id: string
  role: MessageRole
  content: string
  media?: MediaPayload
  timestamp: string
}
