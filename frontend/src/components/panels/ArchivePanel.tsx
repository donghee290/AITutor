import { Archive } from "lucide-react";

interface SessionData {
  id: string;
  concept_id: string;
  topic_name: string;
  title: string;
  created_at: number;
}

interface ArchivePanelProps {
  sessionsList: SessionData[];
}

export default function ArchivePanel({ sessionsList }: ArchivePanelProps) {
  return (
    <div className="w-[350px] sm:w-full h-full min-w-[350px] p-6 overflow-y-auto">
      <div className="flex items-center gap-2 mb-6">
        <Archive className="text-indigo-400" size={24} />
        <h2 className="text-xl font-bold text-white tracking-tight">Session Archive</h2>
      </div>
      
      <div className="flex flex-col gap-3">
        {sessionsList.length === 0 ? (
          <div className="text-slate-400 text-sm">기록된 세션이 없습니다.</div>
        ) : (
          sessionsList.map(s => (
            <a 
              key={s.id} 
              href={`/chat?sessionId=${s.id}&documentId=${s.concept_id}&topicName=${encodeURIComponent(s.topic_name)}`}
              className="flex flex-col p-4 rounded-xl border border-slate-700 bg-slate-900/50 hover:bg-slate-700 transition-colors"
            >
              <span className="text-white font-semibold text-sm mb-1">{s.title}</span>
              <span className="text-slate-400 text-xs">{new Date(s.created_at * 1000).toLocaleString()}</span>
            </a>
          ))
        )}
      </div>
    </div>
  );
}
