'use client'

import { BookOpen, Check } from 'lucide-react'
import { getMasteryStatus, getMasteryStyles } from '@/lib/utils'

interface SidebarProps {
  sessionTitle: string
  masteryScores: Record<string, number>   // entity_id → 0.0~1.0
  conceptId: string
  conceptCompleted: boolean
}

export default function Sidebar({
  sessionTitle,
  masteryScores,
  conceptId,
  conceptCompleted,
}: SidebarProps) {
  const entries = Object.entries(masteryScores)

  return (
    <div className="w-1/4 min-w-[280px] max-w-[340px] bg-slate-800 flex flex-col h-full border-r border-white/5">
      {/* 헤더 */}
      <div className="p-4 border-b border-white/5">
        <div className="flex items-center gap-2">
          <BookOpen className="text-blue-400" size={20} />
          <span className="text-white font-bold">AI Tutor</span>
        </div>
        <p className="text-slate-400 text-sm mt-1 truncate">{sessionTitle}</p>
        {conceptCompleted && (
          <span className="inline-flex items-center gap-1 mt-2 text-xs text-emerald-400 bg-emerald-500/10 border border-emerald-500/20 px-2 py-0.5 rounded-full">
            <Check className="w-3 h-3" /> 챕터 완료
          </span>
        )}
      </div>

      {/* 엔티티 숙련도 */}
      <div className="flex-1 overflow-y-auto p-3">
        <p className="text-xs font-semibold text-slate-500 uppercase tracking-wider px-2 mb-3">
          학습 엔티티
        </p>

        {entries.length === 0 ? (
          <p className="text-slate-600 text-xs px-2">아직 학습된 엔티티가 없습니다.</p>
        ) : (
          <div className="space-y-2">
            {entries.map(([entity, score]) => {
              const status = getMasteryStatus(score)
              const styles = getMasteryStyles(status)
              const pct = Math.round(score * 100)
              return (
                <div key={entity} className="px-2">
                  <div className="flex items-center justify-between mb-1">
                    <span className={`flex items-center gap-1 text-xs font-medium px-2 py-0.5 rounded-full border ${styles}`}>
                      {status === 'mastered' && <Check className="w-3 h-3" />}
                      {entity}
                    </span>
                    <span className="text-xs text-slate-500">{pct}%</span>
                  </div>
                  <div className="w-full bg-slate-700 rounded-full h-1">
                    <div
                      className={`h-full rounded-full transition-all duration-500 ${
                        status === 'mastered'
                          ? 'bg-emerald-500'
                          : status === 'started'
                          ? 'bg-blue-500'
                          : 'bg-slate-600'
                      }`}
                      style={{ width: `${pct}%` }}
                    />
                  </div>
                </div>
              )
            })}
          </div>
        )}
      </div>

      {/* 현재 개념 ID */}
      {conceptId && (
        <div className="p-3 border-t border-white/5">
          <p className="text-xs text-slate-600 font-mono truncate">
            concept: {conceptId}
          </p>
        </div>
      )}
    </div>
  )
}
