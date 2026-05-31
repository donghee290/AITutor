"use client";

import { useState, useRef, useEffect, Suspense } from "react";
import { useSearchParams } from "next/navigation";
import { sendChatMessage, getSessionStatus, getAvailableTopics, getSessions, startSession } from "@/lib/api";
import { motion, AnimatePresence } from "framer-motion";

import Sidebar from "@/components/chat/Sidebar";
import ChatHeader from "@/components/chat/ChatHeader";
import MessageList, { Message } from "@/components/chat/MessageList";
import ChatInput from "@/components/chat/ChatInput";
import GraphPanel from "@/components/panels/GraphPanel";
import ArchivePanel from "@/components/panels/ArchivePanel";

function ChatContent() {
  const searchParams = useSearchParams();
  const sessionId = searchParams.get("sessionId");
  const documentId = searchParams.get("documentId");
  const topicName = searchParams.get("topicName") || documentId;

  const [messages, setMessages] = useState<Message[]>([]);
  const [sessionTitle, setSessionTitle] = useState("로딩 중...");
  const [input, setInput] = useState("");
  const [progress, setProgress] = useState(0);
  const [loading, setLoading] = useState(false);
  const [chapters, setChapters] = useState<any[]>([]);
  const [masteryScores, setMasteryScores] = useState<Record<string, number>>({});

  const [showGraph, setShowGraph] = useState(false);
  const [showArchive, setShowArchive] = useState(false);
  const [sessionsList, setSessionsList] = useState<any[]>([]);
  const [loadingChapter, setLoadingChapter] = useState<string | null>(null);

  const endRef = useRef<HTMLDivElement>(null);

  useEffect(() => {
    if (showArchive) {
      getSessions().then(data => setSessionsList(data)).catch(console.error);
    }
  }, [showArchive]);

  useEffect(() => {
    getAvailableTopics().then(data => {
      const course = data.find((t: any) => t.documentId === documentId);
      if (course && course.chapters) {
        setChapters(course.chapters);
      }
    }).catch(console.error);
  }, [documentId]);

  useEffect(() => {
    endRef.current?.scrollIntoView({ behavior: "smooth" });
  }, [messages]);

  // 세션 정보 복원 (새로고침 대응)
  useEffect(() => {
    if (sessionId) {
      setLoading(true);
      getSessionStatus(sessionId)
        .then((res) => {
          setSessionTitle(res.title);
          if (res.history && res.history.length > 0) {
            setMessages([...res.history] as Message[]);
            setProgress(res.progress);
            setMasteryScores(res.mastery_scores || {});
            if (res.concept_completed) {
              setMessages(prev => [...prev, { role: "system", content: "목표 진도율 달성! 다음 주제로 넘어가셔도 좋습니다." }]);
            }
          }
        })
        .catch((e) => {
          console.error("Session fetch error:", e);
        })
        .finally(() => {
          setLoading(false);
        });
    }
  }, [sessionId, documentId, topicName]);

  if (!sessionId) return <div className="p-8 text-white">잘못된 접근입니다.</div>;

  const handleSend = async () => {
    if (!input.trim()) return;

    const userMsg = input.trim();
    setInput("");
    setMessages(prev => [...prev, { role: "user", content: userMsg }]);
    setLoading(true);

    try {
      const res = await sendChatMessage(sessionId, userMsg);
      setProgress(res.progress);
      if (res.mastery_scores) {
        setMasteryScores(res.mastery_scores);
      }

      setMessages(prev => [
        ...prev,
        {
          role: "tutor",
          content: res.tutor_response,
          media: res.media || undefined
        }
      ]);

      if (res.concept_completed) {
        setMessages(prev => [...prev, { role: "system", content: "목표 진도율 달성! 다음 주제로 넘어가셔도 좋습니다." }]);
      }
    } catch (e) {
      setMessages(prev => [...prev, { role: "system", content: "통신 오류가 발생했습니다." }]);
    } finally {
      setLoading(false);
    }
  };

  const handleChapterClick = async (chapter: any) => {
    if (!documentId) return;
    setLoadingChapter(chapter.id);
    try {
      const res = await startSession(documentId, chapter.name);
      window.location.href = `/chat?sessionId=${res.session_id}&documentId=${documentId}&topicName=${encodeURIComponent(chapter.name)}`;
    } catch (e) {
      console.error(e);
      alert("세션을 시작하는 중 오류가 발생했습니다.");
      setLoadingChapter(null);
    }
  };

  return (
    <div className="flex flex-row h-screen bg-slate-900 text-slate-100 font-sans overflow-hidden">
      <Sidebar
        topicName={topicName || ""}
        chapters={chapters}
        masteryScores={masteryScores}
        loadingChapter={loadingChapter}
        onChapterClick={handleChapterClick}
      />

      <div className="flex-1 flex flex-col relative overflow-hidden bg-slate-900">
        <ChatHeader
          sessionTitle={sessionTitle}
          progress={progress}
          showGraph={showGraph}
          showArchive={showArchive}
          onToggleGraph={() => { setShowGraph(!showGraph); setShowArchive(false); }}
          onToggleArchive={() => { setShowArchive(!showArchive); setShowGraph(false); }}
        />

        <div className="flex-1 flex flex-col overflow-hidden relative">
          <MessageList messages={messages} loading={loading} endRef={endRef} />

          <div className="p-4 sm:p-8 pt-0 w-full max-w-4xl mx-auto z-10">
            <ChatInput
              input={input}
              loading={loading}
              onInputChange={setInput}
              onSend={handleSend}
            />
          </div>

          {/* Absolute Popups (Top-Right Expansion) */}
          <AnimatePresence>
            {(showGraph || showArchive) && (
              <motion.div
                initial={{ scale: 0, opacity: 0, x: 250, y: -400 }}
                animate={{ scale: 1, opacity: 1, x: 0, y: 0 }}
                exit={{ scale: 0, opacity: 0, x: 250, y: -400 }}
                transition={{ type: "spring", damping: 25, stiffness: 200 }}
                className="absolute top-24 right-8 w-[450px] max-w-[90vw] h-[600px] max-h-[70vh] bg-slate-800/95 backdrop-blur-xl border border-slate-700 shadow-[0_32px_64px_-12px_rgba(0,0,0,0.6)] z-50 rounded-3xl overflow-hidden flex flex-col ring-1 ring-white/10"
                style={{ originX: 1, originY: 0 }}
              >
                <div className="flex-1 overflow-hidden relative">
                  {showGraph && <GraphPanel courseName={documentId || undefined} />}
                  {showArchive && <ArchivePanel sessionsList={sessionsList} />}
                </div>

                <button
                  onClick={() => { setShowGraph(false); setShowArchive(false); }}
                  className="absolute top-4 right-4 w-8 h-8 flex items-center justify-center rounded-full bg-slate-700/50 hover:bg-slate-600/50 transition-colors text-slate-400 hover:text-white"
                >
                  ✕
                </button>
              </motion.div>
            )}
          </AnimatePresence>
        </div>
      </div>
    </div>
  );
}

export default function ChatPage() {
  return (
    <Suspense fallback={<div className="p-8 text-white flex justify-center items-center h-screen bg-slate-900">화면을 불러오는 중입니다...</div>}>
      <ChatContent />
    </Suspense>
  );
}
