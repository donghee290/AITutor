'use client'

import { useState, useEffect } from 'react'
import { useRouter } from 'next/navigation'
import { BookOpen } from 'lucide-react'
import { fetchTopics, fetchSessions } from '@/lib/api'
import type { Topic, SessionListItem } from '@/lib/types'
import NewSessionCard from '@/components/NewSessionCard'
import RecentSessionsCard from '@/components/RecentSessionsCard'

const SESSIONS_PER_PAGE = 4

export default function HomePage() {
  const router = useRouter()

  const [topics, setTopics] = useState<Topic[]>([])
  const [sessions, setSessions] = useState<SessionListItem[]>([])
  const [selectedTopic, setSelectedTopic] = useState<Topic | null>(null)
  const [selectedChapterId, setSelectedChapterId] = useState<string>('')
  const [isLoading, setIsLoading] = useState(false)
  const [currentPage, setCurrentPage] = useState(1)
  const [error, setError] = useState<string | null>(null)

  // 초기 데이터 로드
  useEffect(() => {
    Promise.all([fetchTopics(), fetchSessions()])
      .then(([t, s]) => {
        setTopics(t)
        setSessions(s)
        if (t.length > 0) {
          setSelectedTopic(t[0])
          if (t[0].chapters.length > 0) {
            setSelectedChapterId(t[0].chapters[0].id)
          }
        }
      })
      .catch((e) => setError(e.message))
  }, [])

  const handleTopicChange = (topicName: string) => {
    const t = topics.find((x) => x.topicName === topicName) ?? null
    setSelectedTopic(t)
    setSelectedChapterId(t?.chapters[0]?.id ?? '')
  }

  const handleStartSession = async () => {
    if (!selectedTopic || !selectedChapterId) return
    const chapter = selectedTopic.chapters.find((c) => c.id === selectedChapterId)
    if (!chapter) return

    setIsLoading(true)
    try {
      const { startSession } = await import('@/lib/api')
      const res = await startSession({
        concept_id: chapter.id,
        concept_label: chapter.name,
        level: 'beginner',
        age_group: 'adult',
        difficulty: 'normal',
      })
      router.push(`/chat?sessionId=${res.session_id}`)
    } catch (e: unknown) {
      setError(e instanceof Error ? e.message : '세션 시작 실패')
      setIsLoading(false)
    }
  }

  const handleSessionSelect = (sessionId: string) => {
    router.push(`/chat?sessionId=${sessionId}`)
  }

  return (
    <main className="min-h-screen flex flex-col items-center justify-center bg-slate-900 px-4">
      {/* 헤더 */}
      <div className="flex flex-col items-center gap-3 mb-8">
        <BookOpen
          size={40}
          className="drop-shadow-[0_0_12px_rgba(59,130,246,0.8)] text-blue-400"
        />
        <h1 className="text-4xl font-bold text-white tracking-tight">AI Tutor</h1>
        <p className="text-slate-400 text-base">지능형 AI 학습 튜터</p>
      </div>

      {error && (
        <div className="max-w-xl w-full mb-4 bg-red-500/10 border border-red-500/30 rounded-xl px-4 py-3 text-red-400 text-sm">
          ⚠️ {error} — 백엔드 서버가 실행 중인지 확인하세요 (
          <code className="font-mono">uvicorn main:app --reload</code>)
        </div>
      )}

      <div className="max-w-xl w-full mx-auto space-y-4">
        <NewSessionCard
          topics={topics}
          selectedTopic={selectedTopic}
          selectedChapterId={selectedChapterId}
          isLoading={isLoading}
          onTopicChange={handleTopicChange}
          onChapterChange={setSelectedChapterId}
          onStart={handleStartSession}
        />
        <RecentSessionsCard
          sessions={sessions}
          currentPage={currentPage}
          sessionsPerPage={SESSIONS_PER_PAGE}
          onPageChange={setCurrentPage}
          onSessionSelect={handleSessionSelect}
        />
      </div>
    </main>
  )
}
