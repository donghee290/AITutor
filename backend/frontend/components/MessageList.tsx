'use client'

import { useRef, useEffect } from 'react'
import type { UIMessage, MediaPayload } from '@/lib/types'
import UserMessageComponent from '@/components/messages/UserMessage'
import SystemMessage from '@/components/messages/SystemMessage'
import TutorMessage from '@/components/messages/TutorMessage'

interface MessageListProps {
  messages: UIMessage[]
  onShowMedia: (media: MediaPayload) => void
}

export default function MessageList({ messages, onShowMedia }: MessageListProps) {
  const bottomRef = useRef<HTMLDivElement>(null)

  useEffect(() => {
    bottomRef.current?.scrollIntoView({ behavior: 'smooth' })
  }, [messages])

  return (
    <div className="overflow-y-auto flex-1 px-4 py-4 space-y-1">
      {messages.map((msg) => {
        if (msg.role === 'user') {
          return <UserMessageComponent key={msg.id} message={msg} />
        }
        if (msg.role === 'system') {
          return <SystemMessage key={msg.id} message={msg} />
        }
        return (
          <TutorMessage key={msg.id} message={msg} onShowMedia={onShowMedia} />
        )
      })}
      <div ref={bottomRef} />
    </div>
  )
}
