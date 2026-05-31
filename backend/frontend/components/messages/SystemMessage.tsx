'use client'

import type { UIMessage } from '@/lib/types'

export default function SystemMessage({ message }: { message: UIMessage }) {
  return (
    <div className="flex justify-center my-3">
      <span className="bg-slate-800 text-amber-300 text-xs px-4 py-1.5 rounded-full border border-amber-300/20">
        {message.content}
      </span>
    </div>
  )
}
