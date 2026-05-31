import Link from "next/link";
import { BookOpen, Loader2 } from "lucide-react";

interface Chapter {
  id: string;
  name: string;
  entities: Array<{
    id: string;
    type: string;
    description: string;
  }>;
}

interface SidebarProps {
  topicName: string;
  chapters: Chapter[];
  masteryScores: Record<string, number>;
  loadingChapter: string | null;
  onChapterClick: (chapter: Chapter) => void;
}

export default function Sidebar({ topicName, chapters, masteryScores, loadingChapter, onChapterClick }: SidebarProps) {
  // Use trim() to avoid whitespace issues during comparison
  const activeChapter = chapters.find(ch => ch.name.trim() === topicName.trim());

  return (
    <aside className="w-1/4 min-w-[300px] max-w-[360px] bg-slate-800 border-r border-slate-700 flex flex-col p-6 overflow-hidden shrink-0 shadow-xl z-20">
      <div className="shrink-0 mb-4">
        <Link href="/" className="flex items-center gap-3 group hover:opacity-80 transition-opacity cursor-pointer">
          <BookOpen className="w-8 h-8 text-blue-400 group-hover:scale-110 transition-transform" />
          <span className="text-xl font-bold text-white tracking-tight">AI <span className="text-blue-400">Tutor</span></span>
        </Link>
        <h1 className="text-lg font-bold text-white tracking-tight leading-snug mt-6 truncate" title={topicName}>
          학습 주제: {topicName}
        </h1>
      </div>

      {/* Chapter Index Section */}
      <div className="flex-1 flex flex-col min-h-0">
        <div className="mb-4 shrink-0">
          <p className="text-slate-500 text-[10px] font-bold uppercase tracking-[0.2em] mt-6">CURRICULUM INDEX</p>
        </div>
        
        <div className="flex-1 overflow-y-auto pr-2 flex flex-col gap-2 scrollbar-none">
          {chapters.length === 0 && <span className="text-slate-500 text-sm">목차를 불러오는 중...</span>}
          {chapters.map((ch, idx) => {
            const isActive = ch.name.trim() === topicName.trim();
            return (
              <button
                key={ch.id}
                onClick={() => onChapterClick(ch)}
                disabled={loadingChapter !== null || isActive}
                className={`w-full text-left flex items-start gap-3 p-3 rounded-xl transition-all duration-200 border ${
                  isActive 
                    ? "bg-blue-600/90 border-blue-400 shadow-[0_0_15px_rgba(37,99,235,0.3)] cursor-default" 
                    : "bg-slate-900/50 border-slate-700/50 hover:bg-slate-700 hover:border-slate-600 disabled:opacity-50 disabled:cursor-not-allowed"
                }`}
              >
                <span className={`flex items-center justify-center w-6 h-6 rounded-md text-[11px] font-bold shrink-0 mt-0.5 ${
                  isActive ? "bg-white text-blue-600" : "bg-blue-500/20 text-blue-400"
                }`}>
                  {idx + 1}
                </span>
                <span className={`text-sm leading-relaxed flex-1 truncate ${isActive ? "text-white font-bold" : "text-slate-300"}`}>
                  {ch.name}
                </span>
                {loadingChapter === ch.id && <Loader2 className="w-4 h-4 text-white animate-spin shrink-0 mt-1" />}
              </button>
            );
          })}
        </div>
      </div>

      {/* Active Session Entities Section */}
      <div className="shrink-0 mt-6 pt-6 border-t border-slate-700 max-h-[40%] flex flex-col">
        <div className="flex items-center justify-between mb-3">
           <p className="text-slate-500 text-[10px] font-bold uppercase tracking-[0.2em]">CURRENT CONCEPTS</p>
           {activeChapter && activeChapter.entities && activeChapter.entities.length > 0 && (
             <span className="text-[10px] bg-blue-500/10 text-blue-400 px-2 py-0.5 rounded-full font-mono">
               {activeChapter.entities.length}
             </span>
           )}
        </div>
        
        {!activeChapter ? (
          <p className="text-slate-500 text-[11px] italic">현재 챕터를 매칭할 수 없습니다.</p>
        ) : !activeChapter.entities || activeChapter.entities.length === 0 ? (
          <p className="text-slate-500 text-[11px] italic px-1">등록된 엔티티가 없습니다.</p>
        ) : (
          <div className="flex flex-wrap gap-2 overflow-y-auto pr-1 pb-2 scrollbar-none">
            {activeChapter.entities.map((entity) => {
              // Remove prefix: clean label (e.g. "Domain: Entity" -> "Entity")
              const cleanLabel = entity.id.includes(":") ? entity.id.split(":").pop()?.trim() : entity.id;
              const score = masteryScores[entity.id] || 0;
              const isMastered = score >= 1.0;
              const isStarted = score > 0;

              return (
                <div 
                  key={entity.id} 
                  className={`flex items-center px-3 py-1.5 rounded-lg border text-[11px] transition-all duration-300 shadow-sm ${
                    isMastered 
                      ? "bg-emerald-500/20 border-emerald-500/40 text-emerald-300" 
                      : isStarted
                        ? "bg-blue-500/20 border-blue-500/40 text-blue-300"
                        : "bg-slate-900/80 border-slate-700/50 text-slate-400"
                  }`}
                >
                  <span className={`w-1.5 h-1.5 rounded-full mr-2 shrink-0 ${
                    isMastered ? "bg-emerald-400 animate-pulse" : isStarted ? "bg-blue-400" : "bg-slate-600"
                  }`} />
                  <span className="truncate" title={entity.id}>{cleanLabel}</span>
                  {isMastered && <span className="ml-1.5 text-[8px] font-bold">✓</span>}
                </div>
              );
            })}
          </div>
        )}
      </div>
    </aside>
  );
}
