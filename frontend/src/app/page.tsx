"use client";

import { useState, useEffect } from "react";
import { startSession, getAvailableTopics, getSessions } from "@/lib/api";
import { useRouter } from "next/navigation";
import { BookOpen, History, ChevronLeft, ChevronRight, Clock, Loader2 } from "lucide-react";

export default function Home() {
  const router = useRouter();
  const [topics, setTopics] = useState<{ documentId: string, topicName: string }[]>([]);
  const [sessions, setSessions] = useState<any[]>([]);
  const [documentId, setDocumentId] = useState("");
  const [loading, setLoading] = useState(false);
  
  // Pagination State
  const [currentPage, setCurrentPage] = useState(1);
  const itemsPerPage = 5;

  useEffect(() => {
    // 주제 목록 조회
    getAvailableTopics().then(data => {
      setTopics(data);
    }).catch(console.error);

    // 세션 아카이브 조회
    getSessions().then(data => {
      setSessions(data);
    }).catch(console.error);
  }, []);

  // Pagination Logic
  const totalPages = Math.ceil(sessions.length / itemsPerPage);
  const currentSessions = sessions.slice(
    (currentPage - 1) * itemsPerPage,
    currentPage * itemsPerPage
  );

  return (
    <div className="min-h-screen bg-slate-900 flex flex-col items-center justify-center p-4 sm:p-8 font-sans text-slate-100 overflow-hidden">
      <div className="max-w-xl w-full flex flex-col gap-6 h-[90vh] max-h-[800px]">
        {/* Header Section - More Compact */}
        <div className="flex flex-col items-center gap-1 shrink-0">
          <BookOpen className="w-12 h-12 text-blue-400 mb-1 drop-shadow-[0_0_10px_rgba(59,130,246,0.5)]" />
          <h1 className="text-2xl font-bold text-white tracking-tight">AI Tutor</h1>
          <p className="text-slate-400 text-sm">함께 성장하는 AI 튜터</p>
        </div>

        <div className="flex flex-col gap-4 flex-1 overflow-hidden">
          {/* Main Select Card - Slimmer */}
          <div className="backdrop-blur-xl bg-white/5 p-5 rounded-2xl shadow-2xl border border-white/10 shrink-0">
            <div className="flex flex-col gap-3">
              <label className="text-[10px] uppercase tracking-widest text-slate-500 font-bold ml-1">NEW SESSION</label>
              {topics.length === 0 ? (
                <div className="text-xs text-slate-500 py-3 px-4 bg-slate-800/50 rounded-xl border border-slate-700/50 animate-pulse">
                  데이터를 불러오는 중...
                </div>
              ) : (
              <div className="relative">
                <select
                  value={documentId || ""}
                  disabled={loading}
                  onChange={async (e) => {
                    const selected = topics.find(t => t.documentId === e.target.value);
                    if (selected) {
                      setDocumentId(selected.documentId);
                      setLoading(true);
                      try {
                        const data = await startSession(selected.documentId, selected.topicName);
                        router.push(`/chat?sessionId=${data.session_id}&documentId=${selected.documentId}&topicName=${encodeURIComponent(selected.topicName)}`);
                      } catch (err) {
                        alert("세션 시작 실패! 백엔드 서버를 확인해주세요.");
                        console.error(err);
                        setLoading(false);
                      }
                    }
                  }}
                  className={`w-full bg-slate-800/80 backdrop-blur-md border border-slate-700 text-white rounded-xl px-4 py-2.5 focus:outline-none focus:ring-1 focus:ring-blue-500/50 hover:bg-slate-750 transition-all appearance-none cursor-pointer shadow-inner text-sm ${loading ? 'opacity-50 grayscale-[0.5]' : ''}`}
                >
                  <option value="" disabled>
                    {loading ? "학습 환경 생성 중..." : "학습할 주제를 선택하세요"}
                  </option>
                  {topics.map(t => (
                    <option key={t.documentId} value={t.documentId}>
                      {t.topicName}
                    </option>
                  ))}
                </select>
                {loading && (
                  <div className="absolute right-10 top-1/2 -translate-y-1/2 flex items-center">
                    <Loader2 className="w-4 h-4 text-blue-400 animate-spin" />
                  </div>
                )}
              </div>
              )}
            </div>
          </div>

          {/* Session Archive Card - Improved Density */}
          <div className="flex-1 backdrop-blur-xl bg-slate-800/40 p-6 rounded-2xl shadow-2xl border border-white/5 flex flex-col overflow-hidden">
            <div className="flex items-center justify-between mb-3 shrink-0 px-1">
              <div className="flex items-center gap-1.5">
                <History className="text-slate-500" size={12} />
                <h2 className="text-[10px] uppercase tracking-widest text-slate-500 font-bold">RECENT SESSIONS</h2>
              </div>
              <span className="text-[9px] font-mono text-slate-600 uppercase bg-slate-800/50 px-1.5 py-0.5 rounded border border-white/5">
                Count: {sessions.length}
              </span>
            </div>

            <div className="flex-1 flex flex-col gap-2 min-h-0 overflow-y-auto pr-1">
              {sessions.length === 0 ? (
                <div className="flex-1 flex flex-col items-center justify-center text-slate-600 gap-2 border-2 border-dashed border-slate-800 rounded-xl m-1">
                   <Clock className="w-6 h-6 opacity-20" />
                   <p className="text-xs">아직 생성된 기록이 없습니다.</p>
                </div>
              ) : (
                currentSessions.map(s => (
                  <button
                    key={s.id}
                    disabled={loading}
                    onClick={() => {
                        setLoading(true);
                        router.push(`/chat?sessionId=${s.id}&documentId=${s.concept_id}&topicName=${encodeURIComponent(s.topic_name)}`);
                    }}
                    className={`group w-full flex items-center justify-between p-3 rounded-xl bg-white/[0.02] border border-white/[0.04] hover:bg-white/[0.06] hover:border-blue-500/20 transition-all duration-200 text-left ${loading ? 'opacity-40 cursor-not-allowed' : ''}`}
                  >
                    <div className="flex flex-col gap-0.5 overflow-hidden">
                      <span className="text-slate-200 font-medium text-sm truncate group-hover:text-blue-400 transition-colors">
                        {s.title}
                      </span>
                      <div className="flex items-center gap-2 text-slate-500 text-[9px] font-medium tracking-wide uppercase">
                        <span className="whitespace-nowrap">{new Date(s.created_at * 1000).toLocaleDateString()}</span>
                        <span className="w-0.5 h-0.5 rounded-full bg-slate-700" />
                        <span className="line-clamp-1">{s.topic_name}</span>
                      </div>
                    </div>
                    
                    <div className="flex items-center gap-3 shrink-0 h-full ml-4">
                      <div className="flex flex-col items-end gap-1">
                        <div className="w-16 h-1 bg-slate-700 rounded-full overflow-hidden">
                          <div 
                            className="h-full bg-blue-500/80 shadow-[0_0_5px_rgba(59,130,246,0.3)] transition-all duration-500" 
                            style={{ width: `${s.progress}%` }} 
                          />
                        </div>
                        <span className="text-[9px] text-blue-400/80 font-bold">{Math.round(s.progress)}%</span>
                      </div>
                    </div>
                  </button>
                ))
              )}
            </div>

            {/* Pagination Controls - Slimmer */}
            {totalPages > 1 && (
              <div className="flex items-center justify-center gap-3 pt-4 mt-3 border-t border-white/5 shrink-0">
                <button
                  disabled={currentPage === 1}
                  onClick={() => setCurrentPage(p => p - 1)}
                  className="p-1.5 rounded-lg bg-white/5 hover:bg-white/10 disabled:opacity-20 disabled:cursor-not-allowed transition-colors"
                >
                  <ChevronLeft size={14} />
                </button>
                <div className="text-[10px] font-bold text-slate-500">
                  <span className="text-slate-300">{currentPage}</span> / {totalPages}
                </div>
                <button
                  disabled={currentPage === totalPages}
                  onClick={() => setCurrentPage(p => p + 1)}
                  className="p-1.5 rounded-lg bg-white/5 hover:bg-white/10 disabled:opacity-20 disabled:cursor-not-allowed transition-colors"
                >
                  <ChevronRight size={14} />
                </button>
              </div>
            )}
          </div>
        </div>
      </div>
    </div>
  );
}
