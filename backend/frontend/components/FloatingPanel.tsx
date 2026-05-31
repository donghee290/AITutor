'use client'

import { motion } from 'framer-motion'
import { X } from 'lucide-react'

interface FloatingPanelProps {
  title: string
  icon: React.ReactNode
  children: React.ReactNode
  onClose: () => void
}

export default function FloatingPanel({ title, icon, children, onClose }: FloatingPanelProps) {
  return (
    <motion.div
      initial={{ opacity: 0, scale: 0.9 }}
      animate={{ opacity: 1, scale: 1 }}
      exit={{ opacity: 0, scale: 0.9 }}
      transition={{ type: 'spring', damping: 25, stiffness: 200 }}
      style={{ originX: 1, originY: 0 }}
      className="fixed top-20 right-4 z-50 w-[450px] h-[600px] flex flex-col"
    >
      <div className="bg-slate-800/90 backdrop-blur-xl rounded-2xl border border-white/10 shadow-2xl flex flex-col h-full overflow-hidden">
        {/* Header */}
        <div className="flex items-center justify-between px-4 py-3 border-b border-white/5 shrink-0">
          <div className="flex items-center gap-2">
            {icon}
            <h3 className="text-white font-semibold text-sm">{title}</h3>
          </div>
          <button
            onClick={onClose}
            className="p-1 rounded-lg hover:bg-slate-700 transition-all duration-200"
            aria-label="Close panel"
          >
            <X className="w-4 h-4 text-slate-400" />
          </button>
        </div>

        {/* Body */}
        <div className="flex-1 overflow-y-auto p-4">
          {children}
        </div>
      </div>
    </motion.div>
  )
}
