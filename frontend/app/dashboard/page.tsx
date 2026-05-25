"use client";

import { useState, useMemo } from "react";
import { motion } from "framer-motion";
import { BarChart3, Zap, Users, Activity, Target, Sparkles, Box, ShieldCheck } from "lucide-react";
import { Sidebar } from "@/components/dashboard/sidebar";
import { Navbar } from "@/components/dashboard/navbar";
import { MetricCard } from "@/components/common/metric-card";
import { useTasks } from "@/hooks/use-tasks";
import {
  BarChart,
  Bar,
  LineChart,
  Line,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  ResponsiveContainer,
  AreaChart,
  Area
} from "recharts";

const agents = [
  { id: "planner", name: "Planner", type: "research", description: "Query decomposition & planning" },
  { id: "researcher", name: "Researcher", type: "research", description: "Web search & document storage" },
  { id: "fact_checker", name: "Fact Checker", type: "analysis", description: "Claim verification & conflict detection" },
  { id: "writer", name: "Writer", type: "generation", description: "Drafting structured reports" },
  { id: "critic", name: "Critic", type: "validation", description: "Quality control & refinement" },
];

export default function DashboardPage() {
  const [sidebarOpen, setSidebarOpen] = useState(false);
  const { tasks } = useTasks();

  const metrics = useMemo(() => {
    const total = tasks.length;
    const completed = tasks.filter(t => t.status === "completed").length;
    const processing = tasks.filter(t => t.status === "processing" || t.status === "refining" || t.status === "started").length;
    const successRate = total > 0 ? Math.round((completed / total) * 100) : 0;
    
    return { total, completed, processing, successRate };
  }, [tasks]);

  const chartData = useMemo(() => [
    { name: "Mon", tasks: 4, success: 3 },
    { name: "Tue", tasks: 7, success: 6 },
    { name: "Wed", tasks: 5, success: 5 },
    { name: "Thu", tasks: 9, success: 8 },
    { name: "Fri", tasks: tasks.length || 1, success: metrics.completed || 0 },
  ], [tasks, metrics.completed]);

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
                  <Box size={18} className="text-primary" />
                </div>
                <span className="text-xs font-black uppercase tracking-[0.2em] text-white/30">Intelligence Center</span>
              </div>
              <h1 className="text-4xl md:text-5xl font-black mb-3 tracking-tighter">Command <span className="text-primary">Center</span></h1>
              <p className="text-white/40 text-lg">Real-time heuristics and orchestration metrics for the swarm.</p>
            </motion.div>

            {/* Metrics Grid */}
            <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6 mb-12">
              <MetricCard title="System Throughput" value={metrics.total} icon={<Activity className="text-primary" size={24} />} change={12} />
              <MetricCard title="Completed Knowledge" value={metrics.completed} icon={<BarChart3 className="text-accent" size={24} />} change={8} />
              <MetricCard title="Heuristic Success" value={metrics.successRate} unit="%" icon={<Target className="text-secondary" size={24} />} change={2} />
              <MetricCard title="Active Neurons" value={metrics.processing} icon={<Zap className="text-primary animate-pulse" size={24} />} change={0} />
            </div>

            {/* Charts Section */}
            <div className="grid grid-cols-1 lg:grid-cols-3 gap-8 mb-12">
              <motion.div initial={{ opacity: 0, x: -20 }} animate={{ opacity: 1, x: 0 }} className="lg:col-span-2 glass p-8 rounded-[2rem] border border-white/5 relative overflow-hidden">
                <div className="flex items-center justify-between mb-8">
                  <h2 className="text-xl font-bold flex items-center gap-3">
                    <Sparkles className="text-primary" size={20} />
                    Processing Velocity
                  </h2>
                  <div className="flex gap-4">
                    <div className="flex items-center gap-2">
                      <div className="w-2 h-2 rounded-full bg-primary" />
                      <span className="text-[10px] uppercase font-bold text-white/30">Tasks</span>
                    </div>
                    <div className="flex items-center gap-2">
                      <div className="w-2 h-2 rounded-full bg-accent" />
                      <span className="text-[10px] uppercase font-bold text-white/30">Success</span>
                    </div>
                  </div>
                </div>
                <div className="h-[350px] w-full">
                  <ResponsiveContainer width="100%" height="100%">
                    <AreaChart data={chartData}>
                      <defs>
                        <linearGradient id="colorTasks" x1="0" y1="0" x2="0" y2="1">
                          <stop offset="5%" stopColor="#6366f1" stopOpacity={0.3}/>
                          <stop offset="95%" stopColor="#6366f1" stopOpacity={0}/>
                        </linearGradient>
                      </defs>
                      <CartesianGrid strokeDasharray="3 3" stroke="rgba(255,255,255,0.05)" vertical={false} />
                      <XAxis dataKey="name" stroke="rgba(255,255,255,0.2)" fontSize={10} axisLine={false} tickLine={false} />
                      <YAxis stroke="rgba(255,255,255,0.2)" fontSize={10} axisLine={false} tickLine={false} />
                      <Tooltip 
                        contentStyle={{ backgroundColor: "#0a0a0a", border: "1px solid rgba(255,255,255,0.1)", borderRadius: "12px", fontSize: "12px" }}
                        itemStyle={{ color: "#fff" }}
                      />
                      <Area type="monotone" dataKey="tasks" stroke="#6366f1" strokeWidth={3} fillOpacity={1} fill="url(#colorTasks)" />
                      <Line type="monotone" dataKey="success" stroke="#3b82f6" strokeWidth={2} dot={{ r: 4, fill: "#3b82f6" }} />
                    </AreaChart>
                  </ResponsiveContainer>
                </div>
              </motion.div>

              <motion.div initial={{ opacity: 0, x: 20 }} animate={{ opacity: 1, x: 0 }} className="glass p-8 rounded-[2rem] border border-white/5 flex flex-col">
                <h2 className="text-xl font-bold mb-6 flex items-center gap-3">
                  <ShieldCheck className="text-accent" size={20} />
                  Swarm Integrity
                </h2>
                <div className="space-y-6 flex-1">
                  {agents.map((agent, i) => (
                    <div key={agent.id} className="relative">
                      <div className="flex justify-between items-center mb-2">
                        <span className="text-xs font-bold text-white/60">{agent.name}</span>
                        <span className="text-xs font-mono text-primary">{(95 - i * 2)}%</span>
                      </div>
                      <div className="h-1.5 bg-white/5 rounded-full overflow-hidden">
                        <motion.div 
                          initial={{ width: 0 }}
                          animate={{ width: `${95 - i * 2}%` }}
                          transition={{ duration: 1, delay: i * 0.1 }}
                          className="h-full bg-gradient-to-r from-primary to-accent" 
                        />
                      </div>
                    </div>
                  ))}
                </div>
                <div className="mt-8 p-4 bg-white/5 rounded-xl border border-white/5">
                  <p className="text-[10px] text-white/30 uppercase font-black tracking-widest leading-normal">
                    AI Swarm operational status is currently optimal with a nominal latency of 42ms.
                  </p>
                </div>
              </motion.div>
            </div>

            {/* Active Swarm Visualization */}
            <h2 className="text-xl font-bold mb-8 tracking-tight">Active Swarm <span className="text-primary">specialists</span></h2>
            <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-5 gap-6">
              {agents.map((agent, i) => (
                <motion.div 
                  key={agent.id}
                  initial={{ opacity: 0, scale: 0.9 }}
                  animate={{ opacity: 1, scale: 1 }}
                  transition={{ delay: i * 0.05 }}
                  className="p-6 premium-card flex flex-col items-center text-center"
                >
                  <div className="w-16 h-16 rounded-2xl bg-white/5 flex items-center justify-center mb-4 group-hover:bg-primary/20 transition-colors">
                    <Users size={24} className="text-white/40 group-hover:text-primary transition-colors" />
                  </div>
                  <h3 className="font-black text-xs uppercase tracking-widest mb-2">{agent.name}</h3>
                  <p className="text-[10px] text-white/20 leading-relaxed">{agent.description}</p>
                </motion.div>
              ))}
            </div>
          </div>
        </main>
      </div>
    </div>
  );
}
