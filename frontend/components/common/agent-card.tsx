"use client";

import { motion } from "framer-motion";
import { Badge } from "@/components/ui/badge";
import { Brain, Search, ShieldCheck, PenTool, Cpu, Activity, Zap, CheckCircle } from "lucide-react";

interface AgentCardProps {
  agent: {
    id: string;
    name: string;
    type: string;
    description: string;
    status: "active" | "idle" | "offline";
    tasksCompleted?: number;
    successRate?: number;
    lastActive?: string;
  };
  onClick?: () => void;
}

const statusColors = {
  active: "bg-green-500/10 text-green-400 border-green-500/20",
  idle: "bg-yellow-500/10 text-yellow-400 border-yellow-500/20",
  offline: "bg-red-500/10 text-red-400 border-red-500/20",
};

const typeIcons: Record<string, any> = {
  research: Search,
  analysis: ShieldCheck,
  generation: PenTool,
  validation: Cpu,
  planning: Brain
};

export function AgentCard({ agent, onClick }: AgentCardProps) {
  const Icon = typeIcons[agent.type] || Activity;

  return (
    <motion.div
      whileHover={{ y: -5, scale: 1.02 }}
      onClick={onClick}
      className="p-6 glass rounded-[2rem] border border-white/5 hover:border-primary/40 hover:bg-white/[0.05] transition-all duration-300 cursor-pointer group"
    >
      <div className="flex items-start justify-between mb-6">
        <div className="flex items-center gap-4">
          <div className="w-14 h-14 rounded-2xl bg-white/5 border border-white/10 flex items-center justify-center text-primary group-hover:scale-110 transition-transform">
            <Icon size={28} />
          </div>
          <div>
            <h3 className="font-black text-sm text-white group-hover:text-primary transition-colors tracking-tight">
              {agent.name}
            </h3>
            <p className="text-[10px] font-black uppercase tracking-[0.2em] text-white/20">{agent.type} module</p>
          </div>
        </div>
        <Badge
          variant="outline"
          className={`text-[8px] font-black uppercase tracking-widest px-2 py-0.5 rounded-full ${statusColors[agent.status]}`}
        >
          {agent.status}
        </Badge>
      </div>

      <p className="text-xs text-white/40 leading-relaxed mb-6 h-12 line-clamp-3">
        {agent.description}
      </p>

      <div className="grid grid-cols-2 gap-4 pt-6 border-t border-white/5">
        <div className="flex items-center gap-2">
          <CheckCircle size={14} className="text-green-500/50" />
          <div>
            <p className="text-[8px] font-black uppercase tracking-widest text-white/20">Success</p>
            <p className="text-xs font-black text-green-400">{agent.successRate || 98}%</p>
          </div>
        </div>
        <div className="flex items-center gap-2">
          <Zap size={14} className="text-primary/50" />
          <div>
            <p className="text-[8px] font-black uppercase tracking-widest text-white/20">Speed</p>
            <p className="text-xs font-black text-primary">~450ms</p>
          </div>
        </div>
      </div>
    </motion.div>
  );
}
