import { motion, AnimatePresence } from "framer-motion";
import ReactMarkdown from "react-markdown";
import remarkGfm from "remark-gfm";
import { Image as ImageIcon, LayoutTemplate, Activity, Book, MessageSquare, Info, Maximize2, ChevronRight, BarChart3, Presentation } from "lucide-react";
import MermaidDiagram from "@/components/MermaidDiagram";
import { useState } from "react";

export interface Message {
  role: "system" | "user" | "tutor" | "assistant";
  content: string;
  media?: {
    type: string;
    content: string;
    source_name?: string;
    source_url?: string;
  };
}

interface MessageListProps {
  messages: Message[];
  loading: boolean;
  endRef: React.RefObject<HTMLDivElement | null>;
}

export default function MessageList({ messages, loading, endRef }: MessageListProps) {
  return (
    <main className="flex-1 overflow-y-auto p-4 sm:p-10 space-y-12 w-full max-w-[1600px] mx-auto relative">
      {messages.map((m, i) => (
        <MessageItem key={i} m={m} />
      ))}

      {loading && (
        <motion.div initial={{ opacity: 0 }} animate={{ opacity: 1 }} className="flex justify-start">
          <div className="bg-slate-800/50 border border-slate-700/50 rounded-2xl px-6 py-4 shadow-xl">
            <div className="flex gap-2">
              <span className="w-2.5 h-2.5 bg-blue-500 rounded-full animate-bounce"></span>
              <span className="w-2.5 h-2.5 bg-blue-500/70 rounded-full animate-bounce [animation-delay:0.2s]"></span>
              <span className="w-2.5 h-2.5 bg-blue-500/40 rounded-full animate-bounce [animation-delay:0.4s]"></span>
            </div>
          </div>
        </motion.div>
      )}
      <div ref={endRef as React.RefObject<HTMLDivElement>} />
    </main>
  );
}

function MessageItem({ m }: { m: Message }) {
  const [showMedia, setShowMedia] = useState(false);
  const isTutor = m.role === 'tutor' || m.role === 'assistant';
  const hasMedia = !!m.media && m.media.type !== 'none';

  const renderMedia = (media: { type: string; content: string; source_name?: string; source_url?: string }) => {
    return (
      <motion.div
        initial={{ opacity: 0, scale: 0.95, x: 20 }}
        animate={{ opacity: 1, scale: 1, x: 0 }}
        exit={{ opacity: 0, scale: 0.95, x: 20 }}
        className="p-5 bg-slate-800/50 backdrop-blur-sm rounded-2xl border border-slate-700/50 w-full shadow-2xl overflow-hidden self-start sticky top-24"
      >
        <div className="flex items-center justify-between mb-4">
          <div className="flex items-center gap-2 text-blue-400 text-xs font-bold uppercase tracking-widest">
            {media.type === 'image' ? <ImageIcon size={14} /> : media.type === 'table' ? <LayoutTemplate size={14} /> : <BarChart3 size={14} />}
            <span>{media.type} Resources</span>
          </div>
          <button
            onClick={() => setShowMedia(false)}
            className="text-slate-500 hover:text-white transition-colors"
          >
            <ChevronRight size={18} />
          </button>
        </div>

        {media.type === "image" && (
          <div className="flex flex-col gap-3">
            <img src={media.content} alt="Media" className="rounded-xl max-h-[500px] w-full object-contain bg-slate-900/50" />
            {(media.source_url || media.source_name) && (
              <div className="flex justify-end pr-1">
                {media.source_url ? (
                  <a href={media.source_url} target="_blank" rel="noreferrer" className="text-[10px] text-blue-400/70 hover:text-blue-400 hover:underline transition-colors font-medium">
                    🔗 출처: {media.source_name || "자료 링크"}
                  </a>
                ) : (
                  <span className="text-[10px] text-slate-500 font-medium">
                    📁 출처: {media.source_name}
                  </span>
                )}
              </div>
            )}
          </div>
        )}

        {media.type === "video" && (
          <div className="flex flex-col gap-3">
            <div className="aspect-video w-full rounded-xl overflow-hidden shadow-lg border border-white/5">
              <iframe
                src={media.content}
                className="w-full h-full"
                allowFullScreen
              />
            </div>
            {media.source_url && (
              <a href={media.source_url} target="_blank" rel="noreferrer" className="text-[10px] text-red-400/70 hover:text-red-400 hover:underline transition-colors self-end font-medium">
                ▶️ Source: {media.source_name || "YouTube"}
              </a>
            )}
          </div>
        )}

        {media.type === "table" && (
          <div className="prose prose-invert max-w-none text-xs prose-table:w-full prose-table:border-collapse prose-th:px-3 prose-th:py-2 prose-th:border prose-th:border-slate-700 prose-th:bg-blue-900/20 prose-td:px-3 prose-td:py-2 prose-td:border prose-td:border-slate-800">
            <ReactMarkdown remarkPlugins={[remarkGfm]}>{media.content}</ReactMarkdown>
          </div>
        )}

        {media.type === "diagram" && (
          <div className="bg-slate-900/50 p-4 rounded-xl border border-white/5 overflow-x-auto">
            <MermaidDiagram chart={media.content} />
          </div>
        )}
      </motion.div>
    );
  };

  const renderTutorText = (content: string) => {
    try {
      const data = JSON.parse(content);
      if (data.tutor_talk !== undefined || data.knowledge !== undefined || data.interactive_question !== undefined) {
        return (
          <div className="flex flex-col gap-5">
            {data.tutor_talk && (
              <div className="text-[15px] text-slate-200 leading-relaxed font-medium">
                <ReactMarkdown remarkPlugins={[remarkGfm]}>{data.tutor_talk}</ReactMarkdown>
              </div>
            )}

            {data.knowledge && (
              <div className="bg-slate-900/80 border-l-[5px] border-blue-500 rounded-r-2xl rounded-l-md p-5 my-1 shadow-2xl ring-1 ring-white/5 text-[15px]">
                <div className="flex items-center gap-2 mb-3 text-blue-400 font-bold text-[11px] uppercase tracking-[0.15em]">
                  <Book size={14} strokeWidth={2.5} />
                  <span>Academic Concept</span>
                </div>
                <div className="prose prose-invert max-w-none text-slate-100 prose-p:leading-relaxed prose-headings:text-lg prose-headings:mb-3 prose-li:my-1.5 marker:text-blue-500/80">
                  <ReactMarkdown remarkPlugins={[remarkGfm]}>{data.knowledge}</ReactMarkdown>
                </div>
              </div>
            )}

            {data.interactive_question && (
              <div className="flex items-start gap-4 bg-blue-500/10 rounded-2xl p-4 border border-blue-500/20 shadow-lg shadow-blue-500/5">
                <div className="text-[15px] font-semibold text-blue-50/90 leading-relaxed">
                  <ReactMarkdown remarkPlugins={[remarkGfm]}>{data.interactive_question}</ReactMarkdown>
                </div>
              </div>
            )}

            {hasMedia && (
              <div className="flex justify-end mt-4">
                <button
                  onClick={() => setShowMedia(!showMedia)}
                  className={`flex items-center gap-2 px-4 py-2 rounded-xl text-xs font-bold transition-all duration-300 ${
                    showMedia 
                    ? 'bg-slate-800 text-slate-400 hover:text-white border border-slate-700' 
                    : 'bg-blue-600 text-white shadow-lg shadow-blue-600/30 hover:bg-blue-500'
                  }`}
                >
                  {m.media?.type === 'diagram' || m.media?.type === 'table' ? <BarChart3 size={14} /> : <Presentation size={14} />}
                  {showMedia ? '자료 닫기' : (m.media?.type === 'diagram' ? '그래프로 보기' : '시각 자료 보기')}
                  <ChevronRight size={14} className={`transition-transform duration-300 ${showMedia ? 'rotate-180' : ''}`} />
                </button>
              </div>
            )}

            {data.telemetry && (
              <div className="mt-4 pt-4 border-t border-slate-700/40">
                <div className="inline-flex items-center gap-2 px-3 py-1.5 text-[15px] font-mono text-slate-400">
                  <ReactMarkdown remarkPlugins={[remarkGfm]}>{data.telemetry}</ReactMarkdown>
                </div>
              </div>
            )}
          </div>
        );
      }
    } catch (e) { }

    return (
      <div className="prose prose-invert max-w-none prose-p:leading-relaxed prose-a:text-blue-400 prose-headings:text-lg prose-headings:font-bold prose-headings:text-white text-[15px]">
        <ReactMarkdown remarkPlugins={[remarkGfm]}>{content}</ReactMarkdown>
        {hasMedia && (
          <div className="flex justify-end">
            <button
              onClick={() => setShowMedia(!showMedia)}
              className={`flex items-center gap-2 mt-4 px-4 py-2 rounded-xl text-xs font-bold transition-all duration-300 ${
                showMedia 
                ? 'bg-slate-800 text-slate-400 hover:text-white border border-slate-700' 
                : 'bg-blue-600 text-white shadow-lg shadow-blue-600/30 hover:bg-blue-500'
              }`}
            >
              <Presentation size={14} />
              {showMedia ? '자료 닫기' : '시각 자료 보기'}
            </button>
          </div>
        )}
      </div>
    );
  };

  return (
    <motion.div
      layout
      initial={{ opacity: 0, y: 20 }}
      animate={{ opacity: 1, y: 0 }}
      className={`grid gap-8 sm:gap-12 transition-all duration-700 ease-in-out ${showMedia ? 'grid-cols-1 lg:grid-cols-2' : 'grid-cols-1'
        }`}
    >
      <div className={`flex ${m.role === 'user' ? 'justify-end' : 'justify-start'} ${showMedia ? 'lg:border-r lg:border-slate-800/60 lg:pr-12' : ''}`}>
        {m.role === 'system' ? (
          <div className="bg-slate-800/80 text-amber-300 text-xs px-6 py-2.5 rounded-full font-bold tracking-wide border border-amber-500/20 shadow-lg mx-auto">
            {m.content}
          </div>
        ) : (
          <div className={`w-full ${m.role === 'user' ? 'max-w-[85%] lg:max-w-fit' : (showMedia ? 'max-w-full' : 'max-w-4xl')} ${m.role === 'user' ? 'bg-blue-600 shadow-xl ring-1 ring-white/10' : 'bg-slate-800/30 border border-slate-700/50 shadow-xl'} rounded-[20px] px-5 py-4 sm:px-6 sm:py-5`}>
            <div className="text-[15px] leading-relaxed">
              {isTutor ? renderTutorText(m.content) : (
                <div className="whitespace-pre-wrap font-medium text-white tracking-tight">{m.content}</div>
              )}
            </div>
          </div>
        )}
      </div>

      <AnimatePresence>
        {isTutor && showMedia && (
          <div className="w-full flex items-start lg:pl-4">
            <div className="w-full">{renderMedia(m.media!)}</div>
          </div>
        )}
      </AnimatePresence>
    </motion.div>
  );
}
