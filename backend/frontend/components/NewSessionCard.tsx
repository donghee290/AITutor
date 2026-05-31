'use client'

import { Loader2, Plus } from 'lucide-react'
import type { Topic } from '@/lib/types'

interface NewSessionCardProps {
  topics: Topic[]
  selectedTopic: Topic | null
  selectedChapterId: string
  isLoading: boolean
  onTopicChange: (topicName: string) => void
  onChapterChange: (chapterId: string) => void
  onStart: () => void
}

export default function NewSessionCard({
  topics,
  selectedTopic,
  selectedChapterId,
  isLoading,
  onTopicChange,
  onChapterChange,
  onStart,
}: NewSessionCardProps) {
  return (
    <div className="backdrop-blur-xl bg-white/5 rounded-2xl border border-white/10 shadow-2xl p-6">
      <div className="flex items-center gap-2 mb-4">
        <Plus className="w-5 h-5 text-blue-400" />
        <h2 className="text-lg font-semibold text-white">새 세션 시작</h2>
      </div>

      {/* 과목 선택 */}
      <div className="mb-3">
        <label className="text-xs text-slate-400 mb-1 block">과목</label>
        <select
          value={selectedTopic?.topicName ?? ''}
          onChange={(e) => onTopicChange(e.target.value)}
          disabled={isLoading || topics.length === 0}
          className="w-full bg-slate-800 border border-slate-700 text-white rounded-xl px-4 py-3 focus:outline-none focus:ring-2 focus:ring-blue-500 transition-all duration-300 disabled:opacity-50 disabled:cursor-not-allowed"
        >
          {topics.length === 0 && (
            <option value="">로딩 중...</option>
          )}
          {topics.map((t) => (
            <option key={t.topicName} value={t.topicName}>
              {t.topicName}
            </option>
          ))}
        </select>
      </div>

      {/* 챕터 선택 */}
      {selectedTopic && selectedTopic.chapters.length > 0 && (
        <div className="mb-4">
          <label className="text-xs text-slate-400 mb-1 block">챕터</label>
          <select
            value={selectedChapterId}
            onChange={(e) => onChapterChange(e.target.value)}
            disabled={isLoading}
            className="w-full bg-slate-800 border border-slate-700 text-white rounded-xl px-4 py-3 focus:outline-none focus:ring-2 focus:ring-blue-500 transition-all duration-300 disabled:opacity-50 disabled:cursor-not-allowed"
          >
            {selectedTopic.chapters.map((c) => (
              <option key={c.id} value={c.id}>
                {c.name}
              </option>
            ))}
          </select>
        </div>
      )}

      <button
        onClick={onStart}
        disabled={isLoading || !selectedTopic || !selectedChapterId}
        className={`w-full py-3 rounded-xl font-semibold transition-all duration-300 flex items-center justify-center gap-2 ${
          isLoading || !selectedTopic
            ? 'bg-blue-600/50 cursor-not-allowed text-white/70'
            : 'bg-blue-600 hover:bg-blue-500 text-white'
        }`}
      >
        {isLoading ? (
          <>
            <Loader2 className="w-4 h-4 animate-spin" />
            세션 시작 중...
          </>
        ) : (
          '세션 시작'
        )}
      </button>
    </div>
  )
}
