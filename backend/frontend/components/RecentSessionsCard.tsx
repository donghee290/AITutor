'use client'

import { BookOpen, ChevronLeft, ChevronRight, History } from 'lucide-react'
import type { SessionListItem } from '@/lib/types'
import { formatSessionDate, toPercent, paginate, totalPages } from '@/lib/utils'

interface RecentSessionsCardProps {
  sessions: SessionListItem[]
  currentPage: number
  sessionsPerPage: number
  onPageChange: (page: number) => void
  onSessionSelect: (sessionId: string) => void
}

export default function RecentSessionsCard({
  sessions,
  currentPage,
  sessionsPerPage,
  onPageChange,
  onSessionSelect,
}: RecentSessionsCardProps) {
  const pages = totalPages(sessions.length, sessionsPerPage)
  const visible = paginate(sessions, currentPage, sessionsPerPage)

  return (
    <div className="backdrop-blur-xl bg-white/5 rounded-2xl border border-white/10 shadow-2xl p-6">
      <div className="flex items-center justify-between mb-4">
        <div className="flex items-center gap-2">
          <History className="w-5 h-5 text-slate-400" />
          <h2 className="text-lg font-semibold text-white">최근 세션</h2>
        </div>
        <span className="bg-slate-700 text-slate-300 text-xs px-2 py-0.5 rounded-full">
          {sessions.length}
        </span>
      </div>

      {sessions.length === 0 ? (
        <p className="text-slate-500 text-sm text-center py-6">아직 세션이 없습니다.</p>
      ) : (
        <div className="space-y-1">
          {visible.map((s) => {
            const pct = toPercent(s.progress)
            return (
              <div
                key={s.id}
                onClick={() => onSessionSelect(s.id)}
                className="flex items-center gap-3 p-3 rounded-xl hover:bg-white/5 cursor-pointer transition-all duration-300 border border-transparent hover:border-white/10"
              >
                <BookOpen className="w-5 h-5 text-slate-400 shrink-0" />

                <div className="flex-1 min-w-0">
                  <p className="text-white font-medium truncate">{s.title}</p>
                  <div className="flex items-center gap-2 mt-0.5">
                    <span className="text-slate-400 text-sm truncate">{s.topic_name}</span>
                    <span className="text-slate-500 text-xs shrink-0">
                      {formatSessionDate(s.created_at)}
                    </span>
                  </div>
                </div>

                <div className="w-20 shrink-0">
                  <div className="bg-slate-700 rounded-full h-1.5">
                    <div
                      className="bg-gradient-to-r from-blue-500 to-blue-400 h-full rounded-full"
                      style={{ width: `${pct}%` }}
                    />
                  </div>
                  <p className="text-xs text-slate-400 mt-1 text-right">{pct}%</p>
                </div>
              </div>
            )
          })}
        </div>
      )}

      {sessions.length > sessionsPerPage && (
        <div className="flex items-center justify-between mt-4 pt-4 border-t border-white/10">
          <button
            onClick={() => onPageChange(currentPage - 1)}
            disabled={currentPage <= 1}
            className="p-1.5 rounded-lg bg-slate-700/50 hover:bg-slate-700 disabled:opacity-30 disabled:cursor-not-allowed transition-all duration-200"
          >
            <ChevronLeft className="w-4 h-4 text-white" />
          </button>
          <span className="text-slate-400 text-sm">
            {currentPage} / {pages}
          </span>
          <button
            onClick={() => onPageChange(currentPage + 1)}
            disabled={currentPage >= pages}
            className="p-1.5 rounded-lg bg-slate-700/50 hover:bg-slate-700 disabled:opacity-30 disabled:cursor-not-allowed transition-all duration-200"
          >
            <ChevronRight className="w-4 h-4 text-white" />
          </button>
        </div>
      )}
    </div>
  )
}
