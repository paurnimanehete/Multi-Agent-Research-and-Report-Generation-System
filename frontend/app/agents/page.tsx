"use client";

import { useState } from "react";
import { motion } from "framer-motion";
import { Brain, Cpu, FileCheck, PenTool, Search, Activity, ChevronRight, Sparkles, ShieldCheck, Zap } from "lucide-react";
import { Sidebar } from "@/components/dashboard/sidebar";
import { Navbar } from "@/components/dashboard/navbar";
import { useTasks } from "@/hooks/use-tasks";
import { Badge } from "@/components/ui/badge";
import { LogPanel } from "@/components/common/log-panel";

const agentDefinitions = [
  { id: "planner", name: "Planner", icon: <Brain />, description: "Synthesizes complex research queries into granular, multi-stage execution plans.", color: "text-blue-400", bg: "bg-blue-500/10", border: "border-blue-500/20" },
  { id: "researcher", name: "Researcher", icon: <Search />, description: "Orchestrates multi-threaded web crawls and indexes high-fidelity data nodes.", color: "text-cyan-400", bg: "bg-cyan-500/10", border: "border-cyan-500/20" },
  { id: "fact_checker", name: "Fact Checker", icon: <ShieldCheck />, description: "Executes cross-referencing heuristics to eliminate hallucinations and conflicts.", color: "text-green-400", bg: "bg-green-500/10", border: "border-green-500/20" },
  { id: "writer", name: "Writer", icon: <PenTool />, description: "Drafts comprehensive, publication-ready reports with structural integrity.", color: "text-purple-400", bg: "bg-purple-500/10", border: "border-purple-500/20" },
  { id: "critic", name: "Critic", icon: <Cpu />, description: "Applies qualitative audits and triggers recursive refinement loops as needed.", color: "text-red-400", bg: "bg-red-500/10", border: "border-red-500/20" },
];

export default function AgentsPage() {
  const [sidebarOpen, setSidebarOpen] = useState(false);
  const [selectedAgent, setSelectedAgent] = useState(agentDefinitions[0]);
  const { tasks } = useTasks();

  const activeTask = tasks.find(t => t.status === "processing" || t.status === "refining" || t.status === "started");

  return (
    <div className="flex h-screen bg-[#030303] text-white overflow-hidden relative">
      {/* Background Decorative Elements */}
      <div className="absolute top-[-5%] left-[-5%] w-[30%] h-[30%] rounded-full bg-primary/5 blur-[100px] pointer-events-none" />
      <div className="absolute bottom-[-5%] right-[-5%] w-[30%] h-[30%] rounded-full bg-accent/5 blur-[100px] pointer-events-none" />

      <Sidebar open={sidebarOpen} onClose={() => setSidebarOpen(false)} />

      <div className="flex-1 flex flex-col overflow-hidden relative z-10">
        <Navbar onMenuClick={() => setSidebarOpen(true)} />

        <main className="flex-1 overflow-auto custom-scrollbar">
          <div className="p-6 md:p-12 max-w-7xl mx-auto">
            {/* Header */}
            <motion.div initial={{ opacity: 0, y: -20 }} animate={{ opacity: 1, y: 0 }} className="mb-12">
              <div className="flex items-center gap-2 mb-4">
                <div className="w-8 h-8 rounded-lg bg-primary/20 flex items-center justify-center">
                  <Zap size={18} className="text-primary" />
                </div>
                <span className="text-xs font-black uppercase tracking-[0.2em] text-white/30">Swarm Architecture</span>
              </div>
              <h1 className="text-4xl md:text-5xl font-black mb-3 tracking-tighter">Specialist <span className="text-primary">Ecosystem</span></h1>
              <p className="text-white/40 text-lg">Detailed heuristics and operational specs for each agent in the swarm.</p>
            </motion.div>

            <div className="grid grid-cols-1 lg:grid-cols-3 gap-12">
              {/* Agent List */}
              <div className="lg:col-span-1 space-y-4">
                <h2 className="text-sm font-black uppercase tracking-[0.3em] mb-6 text-white/30 flex items-center gap-3">
                  <Activity size={14} className="text-primary" />
                  Neural Nodes
                </h2>
                {agentDefinitions.map((agent, i) => (
                  <motion.div
                    key={agent.id}
                    initial={{ opacity: 0, x: -20 }}
                    animate={{ opacity: 1, x: 0 }}
                    transition={{ delay: i * 0.05 }}
                    onClick={() => setSelectedAgent(agent)}
                    className={`p-6 glass rounded-2xl border transition-all duration-300 cursor-pointer flex items-center gap-5 group ${
                      selectedAgent.id === agent.id ? "border-primary bg-primary/10 shadow-lg shadow-primary/5" : "border-white/5 hover:border-white/20 hover:bg-white/[0.03]"
                    }`}
                  >
                    <div className={`w-14 h-14 rounded-2xl bg-white/5 flex items-center justify-center text-2xl transition-transform group-hover:scale-110 ${agent.color}`}>
                      {agent.icon}
                    </div>
                    <div className="flex-1 min-w-0">
                      <h3 className={`font-bold text-lg leading-none mb-1 ${selectedAgent.id === agent.id ? "text-white" : "text-white/60"}`}>
                        {agent.name}
                      </h3>
                      <p className="text-[10px] text-white/20 font-black uppercase tracking-widest truncate">{agent.id} module</p>
                    </div>
                    {selectedAgent.id === agent.id && (
                      <motion.div layoutId="agent-chevron">
                        <ChevronRight size={20} className="text-primary" />
                      </motion.div>
                    )}
                  </motion.div>
                ))}
              </div>

              {/* Agent Detail & Active Logs */}
              <div className="lg:col-span-2 space-y-8">
                <motion.div 
                  key={selectedAgent.id}
                  initial={{ opacity: 0, scale: 0.98 }}
                  animate={{ opacity: 1, scale: 1 }}
                  className="glass p-10 md:p-12 rounded-[3rem] border border-white/5 relative overflow-hidden"
                >
                  <div className={`absolute top-0 right-0 w-64 h-64 blur-[100px] opacity-10 rounded-full -mr-20 -mt-20 ${selectedAgent.bg}`} />
                  
                  <div className="flex flex-col md:flex-row items-start justify-between gap-8 mb-10 relative z-10">
                    <div className="flex items-center gap-6">
                      <div className={`w-20 h-20 rounded-3xl bg-white/5 flex items-center justify-center text-4xl shadow-2xl ${selectedAgent.color} ${selectedAgent.border}`}>
                        {selectedAgent.icon}
                      </div>
                      <div>
                        <h2 className="text-3xl font-black tracking-tight mb-2">{selectedAgent.name}</h2>
                        <div className="flex gap-2">
                          <Badge variant="outline" className="text-[8px] font-black uppercase tracking-widest border-white/10 bg-white/5 text-white/40">Tier 1 Agent</Badge>
                          <Badge variant="outline" className="text-[8px] font-black uppercase tracking-widest border-primary/20 bg-primary/10 text-primary">Autonomous</Badge>
                        </div>
                      </div>
                    </div>
                  </div>

                  <p className="text-white/60 text-lg leading-relaxed mb-10 max-w-2xl relative z-10">
                    {selectedAgent.description} This agent is equipped with specialized heuristic models designed to optimize its specific role within the research ecosystem.
                  </p>
                  
                  <div className="grid grid-cols-1 md:grid-cols-2 gap-6 relative z-10">
                    <div className="p-6 bg-white/5 rounded-2xl border border-white/5">
                      <h4 className="text-[10px] font-black uppercase tracking-[0.2em] text-primary mb-4 flex items-center gap-2">
                        <Sparkles size={12} />
                        Core Heuristics
                      </h4>
                      <ul className="text-xs space-y-3 text-white/40 font-bold uppercase tracking-wider">
                        <li className="flex items-center gap-3">
                          <div className="w-1.5 h-1.5 rounded-full bg-primary" />
                          Context Window: 128k
                        </li>
                        <li className="flex items-center gap-3">
                          <div className="w-1.5 h-1.5 rounded-full bg-primary" />
                          Precision Weighting
                        </li>
                        <li className="flex items-center gap-3">
                          <div className="w-1.5 h-1.5 rounded-full bg-primary" />
                          Zero-Hallucination Mode
                        </li>
                      </ul>
                    </div>
                    <div className="p-6 bg-white/5 rounded-2xl border border-white/5">
                      <h4 className="text-[10px] font-black uppercase tracking-[0.2em] text-accent mb-4 flex items-center gap-2">
                        <Activity size={12} />
                        Operational Specs
                      </h4>
                      <ul className="text-xs space-y-3 text-white/40 font-bold uppercase tracking-wider">
                        <li className="flex items-center gap-3">
                          <div className="w-1.5 h-1.5 rounded-full bg-accent" />
                          Latency: ~450ms
                        </li>
                        <li className="flex items-center gap-3">
                          <div className="w-1.5 h-1.5 rounded-full bg-accent" />
                          Model: Research-L-v4
                        </li>
                        <li className="flex items-center gap-3">
                          <div className="w-1.5 h-1.5 rounded-full bg-accent" />
                          Auth: DeepMind-v2
                        </li>
                      </ul>
                    </div>
                  </div>
                </motion.div>

                {/* Real-time Activity for the selected agent context */}
                <div className="space-y-6">
                  <div className="flex items-center justify-between">
                    <h3 className="text-xl font-bold tracking-tight">Active Stream <span className="text-primary italic">Telemetry</span></h3>
                    {activeTask && (
                      <div className="flex items-center gap-2 px-3 py-1 rounded-full bg-green-500/10 border border-green-500/20 text-green-500 text-[10px] font-bold uppercase tracking-widest">
                        <div className="w-1.5 h-1.5 rounded-full bg-green-500 animate-pulse" />
                        Pipeline Active
                      </div>
                    )}
                  </div>
                  {activeTask ? (
                    <LogPanel logs={activeTask.execution_logs || []} />
                  ) : (
                    <div className="py-24 text-center glass border border-white/5 rounded-[3rem]">
                      <div className="w-20 h-20 rounded-full bg-white/5 flex items-center justify-center mx-auto mb-6">
                        <Activity className="text-white/10" size={40} />
                      </div>
                      <h4 className="text-xl font-bold mb-2">No Active Telemetry</h4>
                      <p className="text-white/20 font-medium max-w-xs mx-auto">Initiate a research mission to monitor agent activity in real-time.</p>
                    </div>
                  )}
                </div>
              </div>
            </div>
          </div>
        </main>
      </div>
    </div>
  );
}
