import axios from "axios";

const API_BASE_URL = "http://localhost:8000";

// 세션 시작 (콘셉트 지정)
export async function startSession(documentId: string, topicName: string) {
  const response = await axios.post(`${API_BASE_URL}/session/start`, {
    level: "beginner",
    age_group: "adult",
    difficulty: "normal",
    concept_id: documentId,
    concept_label: topicName,
    completed_concept_ids: [],
  });
  return response.data;
}

// 사용 가능한 학습 주제 목록 불러오기
export async function getAvailableTopics() {
  const response = await axios.get(`${API_BASE_URL}/topics`);
  return response.data;
}

// 세션 상태 및 기록 불러오기 (새로고침 시)
export async function getSessionStatus(sessionId: string) {
  const response = await axios.get(`${API_BASE_URL}/session/${sessionId}`);
  return response.data;
}

// 튜터와 채팅
export async function sendChatMessage(sessionId: string, message: string) {
  const response = await axios.post(`${API_BASE_URL}/chat`, {
    session_id: sessionId,
    message: message,
  });
  return response.data;
}

// 전체 그래프 조회
export async function getFullGraph(domain?: string) {
  const url = domain ? `${API_BASE_URL}/graph?domain=${encodeURIComponent(domain)}` : `${API_BASE_URL}/graph`;
  const response = await axios.get(url);
  return response.data;
}

// 전체 세션 아카이브 목록 불러오기
export async function getSessions() {
  const response = await axios.get(`${API_BASE_URL}/sessions`);
  return response.data;
}
