"use client";

import React, { useEffect, useRef, useState } from "react";
import mermaid from "mermaid";

interface MermaidDiagramProps {
  chart: string;
}

export default function MermaidDiagram({ chart }: MermaidDiagramProps) {
  const containerRef = useRef<HTMLDivElement>(null);
  const [errorMsg, setErrorMsg] = useState<string | null>(null);

  useEffect(() => {
    mermaid.initialize({
      startOnLoad: false,
      theme: "dark",
      securityLevel: "loose",
    });

    if (containerRef.current && chart) {
      // Remove any markdown wrappers that Claude might have prepended
      const cleanChart = chart
        .replace(/```mermaid\n?/g, "")
        .replace(/```\n?/g, "")
        .trim();

      const renderChart = async () => {
        try {
          setErrorMsg(null);
          const id = `mermaid-${Math.random().toString(36).substr(2, 9)}`;
          const { svg } = await mermaid.render(id, cleanChart);
          if (containerRef.current) {
            containerRef.current.innerHTML = svg;
          }
        } catch (err) {
          console.error("Mermaid parsing error:", err);
          setErrorMsg(cleanChart);
        }
      };

      renderChart();
    }
  }, [chart]);

  return (
    <div className="flex flex-col w-full items-center">
      <div
        ref={containerRef}
        className="mermaid-container flex justify-center w-full p-4 bg-slate-900/50 rounded-lg overflow-x-auto"
        style={{ display: errorMsg ? 'none' : 'flex' }}
      />
      {errorMsg && (
        <div className="w-full text-left p-4 bg-slate-800 rounded-lg border border-red-500/30">
          <div className="text-red-400 text-sm mb-2 font-bold">차트 생성 실패 (문법 오류)</div>
          <pre className="text-xs text-slate-300 whitespace-pre overflow-x-auto p-2 bg-slate-900 rounded border border-slate-700">{errorMsg}</pre>
        </div>
      )}
    </div>
  );
}
