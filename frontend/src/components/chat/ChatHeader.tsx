import { Share2, Archive } from "lucide-react";

interface ChatHeaderProps {
  sessionTitle: string;
  progress: number;
  showGraph: boolean;
  showArchive: boolean;
  onToggleGraph: () => void;
  onToggleArchive: () => void;
}

export default function ChatHeader({ sessionTitle, progress, showGraph, showArchive, onToggleGraph, onToggleArchive }: ChatHeaderProps) {
  return (
    <header className="bg-slate-800 border-b border-slate-700 p-5 sticky top-0 z-10 shadow-sm flex items-center justify-between">
      <h2 className="font-bold text-lg text-white tracking-tight">{sessionTitle}</h2>
      <div className="flex items-center gap-3">
        <span className="text-sm text-slate-400 hidden sm:inline">세션 달성도</span>
        <div className="w-32 sm:w-48 h-2 bg-slate-700 rounded-full overflow-hidden">
          <div 
            className="h-full bg-gradient-to-r from-blue-500 to-emerald-400 transition-all duration-1000" 
            style={{ width: `${progress}%` }}
          />
        </div>
        <span className="text-sm font-bold text-emerald-400">{progress.toFixed(0)}%</span>
        
        <button 
          onClick={onToggleArchive}
          className={`flex items-center gap-1.5 ml-2 text-xs font-semibold px-3 py-1.5 rounded-full transition-colors ${showArchive ? 'bg-indigo-600 text-white' : 'bg-slate-700 text-slate-300 hover:bg-slate-600'}`}
        >
          <Archive size={14} /> Session Archive
        </button>
        
        <button 
          onClick={onToggleGraph}
          className={`flex items-center gap-1.5 ml-2 text-xs font-semibold px-3 py-1.5 rounded-full transition-colors ${showGraph ? 'bg-blue-600 text-white' : 'bg-slate-700 text-slate-300 hover:bg-slate-600'}`}
        >
          <Share2 size={14} /> Knowledge Graph
        </button>
      </div>
    </header>
  );
}
