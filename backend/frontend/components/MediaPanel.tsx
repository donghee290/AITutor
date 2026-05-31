'use client'

import { Layers, X, ExternalLink } from 'lucide-react'
import ReactMarkdown from 'react-markdown'
import type { MediaPayload } from '@/lib/types'

interface MediaPanelProps {
  media: MediaPayload
  onClose: () => void
}

export default function MediaPanel({ media, onClose }: MediaPanelProps) {
  return (
    <div className="bg-slate-800/50 backdrop-blur-md rounded-2xl border border-white/10 p-4 sticky top-24">
      {/* 헤더 */}
      <div className="flex items-center justify-between mb-4">
        <div className="flex items-center gap-2">
          <Layers className="w-4 h-4 text-blue-400" />
          <span className="text-sm font-semibold text-white">미디어</span>
        </div>
        <button
          onClick={onClose}
          className="p-1 rounded-lg hover:bg-slate-700 transition-all duration-200"
          aria-label="미디어 패널 닫기"
        >
          <X className="w-4 h-4 text-slate-400" />
        </button>
      </div>

      {/* 이미지 */}
      {media.type === 'image' && (
        <div>
          <img
            src={media.content}
            alt={media.query ?? '미디어'}
            className="w-full rounded-xl object-cover"
          />
          {media.source_url && (
            <a
              href={media.source_url}
              target="_blank"
              rel="noopener noreferrer"
              className="text-xs text-blue-400 hover:text-blue-300 mt-2 flex items-center gap-1"
            >
              <ExternalLink className="w-3 h-3" />
              {media.source_name ?? '출처 보기'}
            </a>
          )}
        </div>
      )}

      {/* 비디오 */}
      {media.type === 'video' && (
        <div className="aspect-video rounded-xl overflow-hidden">
          <iframe
            src={media.content}
            className="w-full h-full"
            allowFullScreen
            title={media.query ?? '비디오'}
          />
        </div>
      )}

      {/* 테이블 */}
      {media.type === 'table' && (
        <div className="overflow-x-auto">
          <ReactMarkdown
            components={{
              table: ({ children }) => (
                <table className="w-full text-sm border-collapse">{children}</table>
              ),
              th: ({ children }) => (
                <th className="bg-slate-700 text-slate-200 px-3 py-2 text-left border border-slate-600 font-semibold">
                  {children}
                </th>
              ),
              td: ({ children }) => (
                <td className="px-3 py-2 border border-slate-600 text-slate-300">
                  {children}
                </td>
              ),
              tr: ({ children }) => (
                <tr className="even:bg-slate-800/50">{children}</tr>
              ),
            }}
          >
            {media.content}
          </ReactMarkdown>
        </div>
      )}

      {/* 다이어그램 */}
      {media.type === 'diagram' && (
        <div className="bg-slate-900/50 rounded-xl p-4 border border-slate-700/50">
          <p className="text-xs text-slate-500 mb-2 font-mono">다이어그램 미리보기</p>
          <pre className="text-xs text-slate-400 font-mono whitespace-pre-wrap overflow-x-auto">
            {media.content}
          </pre>
        </div>
      )}

      {/* 쿼리/캡션 */}
      {media.query && (
        <p className="text-xs text-slate-500 mt-3 italic">{media.query}</p>
      )}
    </div>
  )
}
