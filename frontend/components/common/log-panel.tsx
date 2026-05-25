"use client";

import { useEffect, useRef } from "react";
import { Terminal, Cpu, Zap } from "lucide-react";

export function LogPanel({ logs }: { logs: string[] }) {
  const scrollRef = useRef<HTMLDivElement>(null);

  useEffect(() => {
    if (scrollRef.current) {
      scrollRef.current.scrollTop = scrollRef.current.scrollHeight;
    }
  }, [logs]);

  return (
    <div className="glass rounded-[2rem] border border-white/5 overflow-hidden flex flex-col h-[500px] shadow-2xl relative">
      {/* Header */}
      <div className="bg-white/5 px-6 py-4 border-b border-white/5 flex items-center justify-between">
        <div className="flex items-center gap-3">
          <div className="w-8 h-8 rounded-lg bg-primary/20 flex items-center justify-center">
            <Terminal size={16} className="text-primary" />
          </div>
          <span className="text-xs font-black uppercase tracking-[0.2em] text-white/40">
            Agent Pulse Monitor
          </span>
        </div>
        <div className="flex items-center gap-4">
          <div className="flex items-center gap-2">
            <div className="w-1.5 h-1.5 rounded-full bg-green-500 animate-pulse" />
            <span className="text-[10px] font-bold text-white/30 uppercase">Telemetry Live</span>
          </div>
          <div className="flex gap-1.5">
            <div className="w-2.5 h-2.5 rounded-full bg-white/5 border border-white/10" />
            <div className="w-2.5 h-2.5 rounded-full bg-white/5 border border-white/10" />
            <div className="w-2.5 h-2.5 rounded-full bg-white/5 border border-white/10" />
          </div>
        </div>
      </div>

      {/* Content */}
      <div 
        ref={scrollRef}
        className="flex-1 overflow-auto p-6 font-mono text-xs md:text-sm space-y-2 custom-scrollbar bg-black/20"
      >
        {logs.map((log, i) => {
          const isError = log.toLowerCase().includes("failed") || log.toLowerCase().includes("error");
          const isSystem = log.includes("Initializing") || log.includes("Started");
          
          return (
            <div key={i} className="flex gap-4 group hover:bg-white/[0.02] py-1 px-2 rounded-md transition-colors">
              <span className="text-white/10 select-none w-8 text-right font-bold italic">{i + 1}</span>
              <div className="flex-1">
                <span className={
                  isError ? "text-red-400 font-bold" : 
                  isSystem ? "text-primary font-bold" : 
                  "text-white/70"
                }>
                  {log}
                </span>
              </div>
              <div className="opacity-0 group-hover:opacity-100 transition-opacity">
                {isError ? <Zap size={12} className="text-red-500" /> : <Cpu size={12} className="text-white/10" />}
              </div>
            </div>
          );
        })}
        
        {logs.length === 0 && (
          <div className="flex flex-col items-center justify-center h-full text-white/10 space-y-4">
            <div className="w-16 h-16 rounded-full border-2 border-dashed border-white/5 flex items-center justify-center animate-spin-slow">
              <Terminal size={32} />
            </div>
            <p className="text-xs uppercase tracking-widest font-black italic">Awaiting Agent Signal...</p>
          </div>
        )}
      </div>

      {/* Footer Info */}
      <div className="bg-white/[0.02] px-6 py-2 border-t border-white/5 flex items-center justify-between">
        <span className="text-[10px] text-white/20 font-bold uppercase">Stream: 256kbps</span>
        <span className="text-[10px] text-primary font-bold uppercase animate-pulse">Running...</span>
      </div>
    </div>
  );
}
