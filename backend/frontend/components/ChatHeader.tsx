'use client'

import { Archive, Network } from 'lucide-react'

interface ChatHeaderProps {
  sessionTitle: string
  progressPercent: number
  showKnowledgeGraph: boolean
  showSessionArchive: boolean
  onToggleKnowledgeGraph: () => void
  onToggleSessionArchive: () => void
}

export default function ChatHeader({
  sessionTitle,
  progressPercent,
  showKnowledgeGraph,
  showSessionArchive,
  onToggleKnowledgeGraph,
  onToggleSessionArchive,
}: ChatHeaderProps) {
  return (
    <div className="sticky top-0 z-10 bg-slate-800 border-b border-white/5 px-4 py-3 flex items-center gap-4">
      {/* Left: session title */}
      <h2 className="text-white font-semibold text-sm truncate flex-shrink-0 max-w-[200px]">
        {sessionTitle}
      </h2>

      {/* Center: progress bar + percentage */}
      <div className="flex-1 flex items-center gap-3">
        <div className="flex-1 bg-slate-700 rounded-full h-2">
          <div
            className="bg-gradient-to-r from-blue-500 to-emerald-500 h-full rounded-full transition-all duration-500"
            style={{ width: progressPercent + '%' }}
          />
        </div>
        <span className="text-sm font-medium text-slate-300 shrink-0">
          {progressPercent}%
        </span>
      </div>

      {/* Right: toggle buttons */}
      <div className="flex items-center gap-2">
        {/* Session Archive button */}
        <button
          onClick={onToggleSessionArchive}
          className={`flex items-center gap-1.5 px-3 py-1.5 rounded-full text-sm transition-all duration-200 ${
            showSessionArchive
              ? 'bg-blue-600 text-white'
              : 'bg-slate-700 text-slate-300 hover:bg-slate-600 hover:text-white'
          }`}
        >
          <Archive className="w-3.5 h-3.5" />
          Session Archive
        </button>

        {/* Knowledge Graph button */}
        <button
          onClick={onToggleKnowledgeGraph}
          className={`flex items-center gap-1.5 px-3 py-1.5 rounded-full text-sm transition-all duration-200 ${
            showKnowledgeGraph
              ? 'bg-blue-600 text-white'
              : 'bg-slate-700 text-slate-300 hover:bg-slate-600 hover:text-white'
          }`}
        >
          <Network className="w-3.5 h-3.5" />
          Knowledge Graph
        </button>
      </div>
    </div>
  )
}
