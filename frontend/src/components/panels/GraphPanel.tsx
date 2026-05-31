"use client";

import { useEffect, useState, useRef } from "react";
import dynamic from "next/dynamic";
import { getFullGraph } from "@/lib/api";
import { RefreshCw } from "lucide-react";

// SSR을 비활성화하여 클라이언트 측에서만 로드되는 ForceGraph 컴포넌트
const ForceGraph2D = dynamic(() => import("react-force-graph-2d"), {
  ssr: false,
});

export default function GraphPanel({ courseName }: { courseName?: string }) {
  const fgRef = useRef<any>(null);
  const [graphData, setGraphData] = useState({ nodes: [], links: [] });
  const [loading, setLoading] = useState(true);
  const [dimensions, setDimensions] = useState({ width: 0, height: 0 });
  const containerRef = useRef<HTMLDivElement>(null);

  const fetchGraph = async () => {
    setLoading(true);
    try {
      const data = await getFullGraph(courseName);
      const formattedData = {
        nodes: data.nodes.map((n: any) => {
          // 이름 앞의 숫자 넘버링(예: "1. ") 제거
          const cleanName = n.label.replace(/^\d+\.\s*/, "");
          return {
            id: n.id,
            name: cleanName,
            val: 8, // 모든 노드 크기를 동일(8)하게 통일
            color: n.status === "completed" ? "#10b981" : n.status === "in_progress" ? "#3b82f6" : "#64748b",
            status: n.status,
            progress: n.progress
          };
        }),
        links: data.edges.map((e: any) => ({
          source: e.source,
          target: e.target,
          type: e.type,
          label: e.type
        }))
      };
      setGraphData(formattedData as any);
    } catch (e) {
      console.error("그래프 조회 실패", e);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchGraph();
  }, [courseName]);

  // 그래프 물리 시뮬레이션 설정 (간격 넓히기)
  useEffect(() => {
    if (fgRef.current) {
      // 노드 간의 척력(밀어내는 힘) 강화
      fgRef.current.d3Force("charge").strength(-200);
      // 링크의 기본 길이 연장
      fgRef.current.d3Force("link").distance(80);
    }
  }, [graphData]);

  useEffect(() => {
    if (!containerRef.current) return;
    const observer = new ResizeObserver(entries => {
      setDimensions({
        width: entries[0].contentRect.width,
        height: entries[0].contentRect.height
      });
    });
    observer.observe(containerRef.current);
    return () => observer.disconnect();
  }, []);

  return (
    <div className="flex flex-col h-full bg-slate-900/50 relative overflow-hidden">
      {/* 범례 및 컨트롤 패널 */}
      <div className="absolute top-4 left-4 right-4 z-10 bg-slate-800/90 backdrop-blur-sm p-3 rounded-lg shadow-lg border border-slate-700">
        <div className="flex justify-between items-center mb-2">
          <h3 className="text-white font-bold text-sm">지식 맵 (Knowledge Graph)</h3>
          <button 
            onClick={fetchGraph} 
            className="p-1.5 bg-slate-700 hover:bg-slate-600 rounded-md transition-colors text-slate-300"
          >
            <RefreshCw size={14} className={loading ? "animate-spin" : ""} />
          </button>
        </div>
        <div className="flex gap-3 text-[10px] font-semibold">
          <div className="flex items-center gap-1.5"><span className="w-2.5 h-2.5 rounded-full bg-slate-500"></span> 대기중</div>
          <div className="flex items-center gap-1.5"><span className="w-2.5 h-2.5 rounded-full bg-blue-500"></span> 진행중</div>
          <div className="flex items-center gap-1.5"><span className="w-2.5 h-2.5 rounded-full bg-emerald-500"></span> 완료됨</div>
        </div>
      </div>

      {/* 그래프 렌더링 영역 */}
      <div ref={containerRef} className="flex-1 w-full h-full relative cursor-move">
        {!loading && typeof window !== "undefined" && dimensions.width > 0 && (
          <ForceGraph2D
            ref={fgRef}
            graphData={graphData}
            width={dimensions.width}
            height={dimensions.height}
            nodeCanvasObject={(node: any, ctx: CanvasRenderingContext2D, globalScale: number) => {
              const label = `${node.name} (${node.progress}%)`;
              const fontSize = 9 / globalScale;
              ctx.font = `${fontSize}px Inter, "Pretendard Variable", sans-serif`;
              
              // 1. 노드 원 그리기
              ctx.beginPath();
              ctx.arc(node.x, node.y, node.val, 0, 2 * Math.PI, false);
              ctx.fillStyle = node.color;
              ctx.fill();
              
              // 2. 테두리
              ctx.strokeStyle = "rgba(255,255,255,0.2)";
              ctx.lineWidth = 1 / globalScale;
              ctx.stroke();

              // 3. 라벨 텍스트 그리기 (노드 하단)
              ctx.textAlign = 'center';
              ctx.textBaseline = 'top';
              ctx.fillStyle = 'rgba(255, 255, 255, 0.85)';
              ctx.fillText(label, node.x, node.y + node.val + 2);
            }}
            nodeColor="color"
            nodeRelSize={4}
            linkColor={() => "rgba(255,255,255,0.15)"}
            linkDirectionalArrowLength={2.5}
            linkDirectionalArrowRelPos={1}
            d3AlphaDecay={0.02}
            d3VelocityDecay={0.3}
          />
        )}
      </div>
    </div>
  );
}
