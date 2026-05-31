import { Send } from "lucide-react";

interface ChatInputProps {
  input: string;
  loading: boolean;
  onInputChange: (val: string) => void;
  onSend: () => void;
}

export default function ChatInput({ input, loading, onInputChange, onSend }: ChatInputProps) {
  return (
    <footer className="bg-slate-900 border-t border-slate-800 p-4 pb-8">
      <form onSubmit={(e) => { e.preventDefault(); onSend(); }} className="max-w-4xl mx-auto relative flex items-center">
        <input
          type="text"
          value={input}
          onChange={e => onInputChange(e.target.value)}
          disabled={loading}
          placeholder="답변을 작성하거나 궁금한 점을 질문해 보세요..."
          className="w-full bg-slate-800 border border-slate-700 text-white rounded-full pl-6 pr-14 py-4 focus:outline-none focus:ring-2 focus:ring-blue-500 shadow-inner"
        />
        <button 
          type="submit" 
          disabled={!input.trim() || loading}
          className="absolute right-2 p-2 bg-blue-600 hover:bg-blue-500 disabled:bg-slate-700 text-white rounded-full transition-colors"
        >
          <Send size={20} />
        </button>
      </form>
    </footer>
  );
}
