// ── 백엔드 API 클라이언트 ────────────────────────────────────────────────
import type {
  Topic,
  SessionListItem,
  StartSessionRequest,
  StartSessionResponse,
  SessionStatusResponse,
  ChatRequest,
  ChatResponse,
  GraphData,
} from './types'

const BASE_URL = process.env.NEXT_PUBLIC_API_URL ?? 'http://localhost:8000'

async function request<T>(path: string, init?: RequestInit): Promise<T> {
  const res = await fetch(`${BASE_URL}${path}`, {
    headers: { 'Content-Type': 'application/json' },
    ...init,
  })
  if (!res.ok) {
    const text = await res.text().catch(() => res.statusText)
    throw new Error(`API ${path} → ${res.status}: ${text}`)
  }
  return res.json() as Promise<T>
}

// GET /topics
export function fetchTopics(): Promise<Topic[]> {
  return request<Topic[]>('/topics')
}

// GET /sessions
export function fetchSessions(): Promise<SessionListItem[]> {
  return request<SessionListItem[]>('/sessions')
}

// POST /session/start
export function startSession(body: StartSessionRequest): Promise<StartSessionResponse> {
  return request<StartSessionResponse>('/session/start', {
    method: 'POST',
    body: JSON.stringify(body),
  })
}

// GET /session/{id}
export function fetchSession(sessionId: string): Promise<SessionStatusResponse> {
  return request<SessionStatusResponse>(`/session/${sessionId}`)
}

// POST /chat
export function sendChat(body: ChatRequest): Promise<ChatResponse> {
  return request<ChatResponse>('/chat', {
    method: 'POST',
    body: JSON.stringify(body),
  })
}

// GET /graph
export function fetchGraph(domain?: string): Promise<GraphData> {
  const qs = domain ? `?domain=${encodeURIComponent(domain)}` : ''
  return request<GraphData>(`/graph${qs}`)
}
