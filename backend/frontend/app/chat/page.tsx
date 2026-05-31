'use client'

import { Suspense, useState, useEffect, useCallback } from 'react'
import { useRouter, useSearchParams } from 'next/navigation'
import { motion, AnimatePresence } from 'framer-motion'
import { Network, Archive, Loader2 } from 'lucide-react'

import Sidebar from '@/components/Sidebar'
import ChatHeader from '@/components/ChatHeader'
import MessageList from '@/components/MessageList'
import ChatInput from '@/components/ChatInput'
import MediaPanel from '@/components/MediaPanel'
import FloatingPanel from '@/components/FloatingPanel'

import { fetchSession, sendChat, fetchGraph } from '@/lib/api'
import type {
  UIMessage,
  MediaPayload,
  SessionStatusResponse,
  GraphData,
} from '@/lib/types'
import { toPercent } from '@/lib/utils'

// ── 내부 컴포넌트 (useSearchParams 사용) ────────────────────────────────
function ChatPageInner() {
  const router = useRouter()
  const searchParams = useSearchParams()
  const sessionId = searchParams.get('sessionId') ?? ''

  // ── 세션 메타 ──────────────────────────────────────────────────────────
  const [sessionTitle, setSessionTitle] = useState('')
  const [progress, setProgress] = useState(0)
  const [conceptCompleted, setConceptCompleted] = useState(false)
  const [masteryScores, setMasteryScores] = useState<Record<string, number>>({})
  const [conceptId, setConceptId] = useState('')

  // ── 메시지 ─────────────────────────────────────────────────────────────
  const [messages, setMessages] = useState<UIMessage[]>([])
  const [inputValue, setInputValue] = useState('')
  const [isLoading, setIsLoading] = useState(false)

  // ── 미디어 패널 ────────────────────────────────────────────────────────
  const [showMediaPanel, setShowMediaPanel] = useState(false)
  const [activeMedia, setActiveMedia] = useState<MediaPayload | null>(null)

  // ── 플로팅 패널 ────────────────────────────────────────────────────────
  const [showKnowledgeGraph, setShowKnowledgeGraph] = useState(false)
  const [showSessionArchive, setShowSessionArchive] = useState(false)
  const [graphData, setGraphData] = useState<GraphData | null>(null)

  // ── 초기 세션 로드 ─────────────────────────────────────────────────────
  const loadSession = useCallback(async () => {
    if (!sessionId) { router.replace('/'); return }
    try {
      const data: SessionStatusResponse = await fetchSession(sessionId)
      setSessionTitle(data.title)
      setProgress(data.progress)
      setConceptCompleted(data.concept_completed)
      setMasteryScores(data.mastery_scores)

      // history → UIMessage 변환
      const msgs: UIMessage[] = data.history.map((turn, i) => ({
        id: `hist-${i}`,
        role: turn.role,
        content: turn.content,
        media: turn.media,
        timestamp: new Date().toISOString(),
      }))
      setMessages(msgs)
    } catch {
      router.replace('/')
    }
  }, [sessionId, router])

  useEffect(() => { loadSession() }, [loadSession])

  // ── 채팅 전송 ──────────────────────────────────────────────────────────
  const handleSendMessage = async (text: string) => {
    if (!sessionId) return
    setIsLoading(true)

    // 사용자 메시지 즉시 추가
    const userMsg: UIMessage = {
      id: `user-${Date.now()}`,
      role: 'user',
      content: text,
      timestamp: new Date().toISOString(),
    }
    setMessages((prev) => [...prev, userMsg])

    try {
      const res = await sendChat({ session_id: sessionId, message: text })

      // 튜터 응답 추가
      const tutorMsg: UIMessage = {
        id: `tutor-${Date.now()}`,
        role: 'tutor',
        content: res.tutor_response,
        media: res.media ?? undefined,
        timestamp: new Date().toISOString(),
      }
      setMessages((prev) => [...prev, tutorMsg])
      setProgress(res.progress)
      setConceptCompleted(res.concept_completed)
      setMasteryScores(res.mastery_scores)

      // 개념 완료 시스템 메시지
      if (res.concept_completed) {
        setMessages((prev) => [
          ...prev,
          {
            id: `sys-${Date.now()}`,
            role: 'system',
            content: '🎉 챕터 학습 완료! 다음 챕터로 이동하세요.',
            timestamp: new Date().toISOString(),
          },
        ])
      }
    } catch (e: unknown) {
      setMessages((prev) => [
        ...prev,
        {
          id: `err-${Date.now()}`,
          role: 'system',
          content: `오류: ${e instanceof Error ? e.message : '알 수 없는 오류'}`,
          timestamp: new Date().toISOString(),
        },
      ])
    } finally {
      setIsLoading(false)
    }
  }

  // ── 미디어 패널 ────────────────────────────────────────────────────────
  const handleShowMedia = (media: MediaPayload) => {
    setActiveMedia(media)
    setShowMediaPanel(true)
  }
  const handleHideMedia = () => {
    setShowMediaPanel(false)
    setTimeout(() => setActiveMedia(null), 300)
  }

  // ── 플로팅 패널 ────────────────────────────────────────────────────────
  const handleToggleKnowledgeGraph = async () => {
    setShowKnowledgeGraph((prev) => {
      const next = !prev
      if (next) setShowSessionArchive(false)
      return next
    })
    if (!graphData) {
      try {
        const data = await fetchGraph()
        setGraphData(data)
      } catch { /* 무시 */ }
    }
  }
  const handleToggleSessionArchive = () => {
    setShowSessionArchive((prev) => {
      const next = !prev
      if (next) setShowKnowledgeGraph(false)
      return next
    })
  }

  // ── 로딩 중 ────────────────────────────────────────────────────────────
  if (!sessionTitle && !messages.length) {
    return (
      <div className="h-screen bg-slate-900 flex items-center justify-center">
        <Loader2 className="w-8 h-8 animate-spin text-blue-400" />
      </div>
    )
  }

  const progressPct = toPercent(progress)

  return (
    <div className="h-screen flex overflow-hidden bg-slate-900">
      {/* 사이드바 */}
      <Sidebar
        sessionTitle={sessionTitle}
        masteryScores={masteryScores}
        conceptId={conceptId}
        conceptCompleted={conceptCompleted}
      />

      {/* 메인 영역 */}
      <div className="flex flex-col flex-1 overflow-hidden relative">
        <ChatHeader
          sessionTitle={sessionTitle}
          progressPercent={progressPct}
          showKnowledgeGraph={showKnowledgeGraph}
          showSessionArchive={showSessionArchive}
          onToggleKnowledgeGraph={handleToggleKnowledgeGraph}
          onToggleSessionArchive={handleToggleSessionArchive}
        />

        {/* 동적 레이아웃 */}
        <motion.div layout className="flex flex-1 overflow-hidden gap-4 px-4 py-2">
          {/* 채팅 컬럼 */}
          <motion.div
            layout
            className={`flex flex-col overflow-hidden ${showMediaPanel ? 'w-1/2' : 'flex-1'}`}
          >
            <MessageList messages={messages} onShowMedia={handleShowMedia} />
            <ChatInput
              value={inputValue}
              isLoading={isLoading}
              onChange={setInputValue}
              onSubmit={handleSendMessage}
            />
          </motion.div>

          {/* 미디어 패널 */}
          <AnimatePresence>
            {showMediaPanel && activeMedia && (
              <motion.div
                layout
                key="media-panel"
                initial={{ opacity: 0, x: 40 }}
                animate={{ opacity: 1, x: 0 }}
                exit={{ opacity: 0, x: 40 }}
                transition={{ type: 'spring', damping: 25, stiffness: 200 }}
                className="w-1/2 overflow-y-auto"
              >
                <MediaPanel media={activeMedia} onClose={handleHideMedia} />
              </motion.div>
            )}
          </AnimatePresence>
        </motion.div>

        {/* 지식 그래프 패널 */}
        <AnimatePresence>
          {showKnowledgeGraph && (
            <FloatingPanel
              key="kg"
              title="지식 그래프"
              icon={<Network className="w-4 h-4 text-blue-400" />}
              onClose={handleToggleKnowledgeGraph}
            >
              <KnowledgeGraphContent graphData={graphData} masteryScores={masteryScores} />
            </FloatingPanel>
          )}
        </AnimatePresence>

        {/* 세션 아카이브 패널 */}
        <AnimatePresence>
          {showSessionArchive && (
            <FloatingPanel
              key="archive"
              title="세션 아카이브"
              icon={<Archive className="w-4 h-4 text-blue-400" />}
              onClose={handleToggleSessionArchive}
            >
              <SessionArchiveContent
                sessionTitle={sessionTitle}
                progress={progressPct}
                conceptCompleted={conceptCompleted}
                masteryScores={masteryScores}
              />
            </FloatingPanel>
          )}
        </AnimatePresence>
      </div>
    </div>
  )
}

// ── 지식 그래프 패널 내용 ────────────────────────────────────────────────
function KnowledgeGraphContent({
  graphData,
  masteryScores,
}: {
  graphData: GraphData | null
  masteryScores: Record<string, number>
}) {
  if (!graphData) {
    return (
      <div className="flex items-center justify-center h-full">
        <Loader2 className="w-6 h-6 animate-spin text-blue-400" />
      </div>
    )
  }

  return (
    <div className="space-y-3">
      <p className="text-white font-semibold text-sm mb-3">개념 관계도</p>
      {graphData.nodes.map((node) => {
        const score = masteryScores[node.id] ?? node.progress ?? 0
        const pct = Math.round(score * 100)
        return (
          <div key={node.id} className="space-y-1">
            <div className="flex items-center justify-between">
              <span className="text-slate-300 text-xs truncate max-w-[280px]">{node.label}</span>
              <span className="text-xs text-slate-500 shrink-0 ml-2">{pct}%</span>
            </div>
            <div className="w-full bg-slate-700 rounded-full h-1.5">
              <div
                className={`h-full rounded-full transition-all duration-500 ${
                  pct >= 100 ? 'bg-emerald-500' : pct > 0 ? 'bg-blue-500' : 'bg-slate-600'
                }`}
                style={{ width: `${pct}%` }}
              />
            </div>
          </div>
        )
      })}
    </div>
  )
}

// ── 세션 아카이브 패널 내용 ──────────────────────────────────────────────
function SessionArchiveContent({
  sessionTitle,
  progress,
  conceptCompleted,
  masteryScores,
}: {
  sessionTitle: string
  progress: number
  conceptCompleted: boolean
  masteryScores: Record<string, number>
}) {
  const entries = Object.entries(masteryScores)

  return (
    <div className="space-y-4">
      <div className="bg-slate-700/40 rounded-xl p-4 border border-white/5">
        <p className="text-white font-semibold text-sm">{sessionTitle}</p>
        <div className="flex items-center gap-2 mt-2">
          <div className="flex-1 bg-slate-600 rounded-full h-1.5">
            <div
              className="bg-gradient-to-r from-blue-500 to-emerald-500 h-full rounded-full"
              style={{ width: `${progress}%` }}
            />
          </div>
          <span className="text-xs text-slate-400 shrink-0">{progress}%</span>
        </div>
        {conceptCompleted && (
          <p className="text-emerald-400 text-xs mt-2">✓ 챕터 완료</p>
        )}
      </div>

      {entries.length > 0 && (
        <div>
          <p className="text-slate-400 text-xs font-semibold uppercase tracking-wider mb-2">
            엔티티 숙련도
          </p>
          <div className="space-y-2">
            {entries.map(([entity, score]) => (
              <div key={entity} className="flex items-center justify-between">
                <span className="text-slate-300 text-xs truncate max-w-[280px]">{entity}</span>
                <span
                  className={`text-xs shrink-0 ml-2 ${
                    score >= 1 ? 'text-emerald-400' : score > 0 ? 'text-blue-400' : 'text-slate-500'
                  }`}
                >
                  {Math.round(score * 100)}%
                </span>
              </div>
            ))}
          </div>
        </div>
      )}
    </div>
  )
}

// ── 기본 export (Suspense 래퍼) ──────────────────────────────────────────
export default function ChatPage() {
  return (
    <Suspense
      fallback={
        <div className="h-screen bg-slate-900 flex items-center justify-center">
          <Loader2 className="w-8 h-8 animate-spin text-blue-400" />
        </div>
      }
    >
      <ChatPageInner />
    </Suspense>
  )
}
