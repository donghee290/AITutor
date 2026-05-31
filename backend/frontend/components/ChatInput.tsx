'use client'

import { useRef, useEffect } from 'react'
import { Send, Loader2 } from 'lucide-react'

interface ChatInputProps {
  value: string
  isLoading: boolean
  onChange: (value: string) => void
  onSubmit: (message: string) => void
}

export default function ChatInput({ value, isLoading, onChange, onSubmit }: ChatInputProps) {
  const textareaRef = useRef<HTMLTextAreaElement>(null)

  useEffect(() => {
    const textarea = textareaRef.current
    if (!textarea) return
    textarea.style.height = 'auto'
    textarea.style.height = Math.min(textarea.scrollHeight, 200) + 'px'
  }, [value])

  const handleSubmit = () => {
    if (value.trim()) {
      onSubmit(value.trim())
      onChange('')
    }
  }

  const handleKeyDown = (e: React.KeyboardEvent<HTMLTextAreaElement>) => {
    if (e.key === 'Enter' && !e.shiftKey && !isLoading) {
      e.preventDefault()
      handleSubmit()
    }
  }

  const isActive = value.trim().length > 0 && !isLoading

  return (
    <div className="sticky bottom-0 px-4 pb-4 pt-2 bg-gradient-to-t from-slate-900 to-transparent">
      <div className="flex items-end gap-3 bg-slate-800 border border-white/10 rounded-2xl px-4 py-3 shadow-2xl">
        <textarea
          ref={textareaRef}
          value={value}
          rows={1}
          placeholder="Ask a question or share your thoughts..."
          disabled={isLoading}
          className="flex-1 bg-transparent text-white placeholder-slate-500 resize-none outline-none text-sm leading-relaxed max-h-[200px] overflow-y-auto"
          onChange={(e) => onChange(e.target.value)}
          onKeyDown={handleKeyDown}
        />
        <button
          onClick={handleSubmit}
          disabled={!value.trim() || isLoading}
          className={`p-2 rounded-xl transition-all duration-200 flex items-center justify-center ${
            isActive
              ? 'bg-blue-600 hover:bg-blue-500 text-white'
              : 'bg-slate-700 text-slate-500 cursor-not-allowed'
          }`}
        >
          {isLoading ? (
            <Loader2 className="w-4 h-4 animate-spin" />
          ) : (
            <Send className="w-4 h-4" />
          )}
        </button>
      </div>
    </div>
  )
}
