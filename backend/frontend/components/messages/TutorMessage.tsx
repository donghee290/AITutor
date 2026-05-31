'use client'

import ReactMarkdown from 'react-markdown'
import { Image as ImageIcon } from 'lucide-react'
import type { UIMessage, MediaPayload } from '@/lib/types'

interface TutorMessageProps {
  message: UIMessage
  onShowMedia: (media: MediaPayload) => void
}

const proseClasses = 'prose-custom text-slate-200 text-sm leading-relaxed'

export default function TutorMessage({ message, onShowMedia }: TutorMessageProps) {
  const hasMedia = message.media && message.media.type !== 'none'

  return (
    <div className="flex justify-start mb-2">
      <div className="bg-slate-800/30 border border-white/5 rounded-2xl px-4 py-3 max-w-[85%] text-sm">
        <ReactMarkdown className={proseClasses}>
          {message.content}
        </ReactMarkdown>

        {hasMedia && (
          <div className="mt-3 flex">
            <button
              onClick={() => onShowMedia(message.media!)}
              className="flex items-center gap-1.5 bg-blue-600/20 hover:bg-blue-600/40 text-blue-300 text-xs px-3 py-1.5 rounded-lg transition-all duration-200 border border-blue-500/20"
            >
              <ImageIcon className="w-3.5 h-3.5" />
              미디어 보기
            </button>
          </div>
        )}
      </div>
    </div>
  )
}
