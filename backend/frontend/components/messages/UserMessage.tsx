'use client'

import type { UIMessage } from '@/lib/types'

export default function UserMessageComponent({ message }: { message: UIMessage }) {
  return (
    <div className="flex justify-end mb-2">
      <div className="bg-blue-600 text-white rounded-2xl rounded-br-sm px-4 py-2.5 max-w-[75%] text-sm leading-relaxed">
        {message.content}
      </div>
    </div>
  )
}
