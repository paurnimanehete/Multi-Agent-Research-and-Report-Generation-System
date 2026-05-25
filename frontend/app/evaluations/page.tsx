"use client";

import { useState } from "react";
import { motion } from "framer-motion";
import { Sidebar } from "@/components/dashboard/sidebar";
import { Navbar } from "@/components/dashboard/navbar";
import { Card, CardHeader, CardTitle, CardContent } from "@/components/ui/card";
import { 
  BarChart, Bar, LineChart, Line, PieChart, Pie, Cell, 
  XAxis, YAxis, Tooltip, Legend, ResponsiveContainer, AreaChart, Area 
} from "recharts";
import { Shield, CheckCircle, AlertTriangle, HelpCircle, Activity, Award, Check } from "lucide-react";

// Mock Premium Academic Evaluation Data
const RELIABILITY_DATA = [
  { name: "Academic PDFs (.pdf)", count: 8, score: 95, color: "#6366f1" },
  { name: "Institutional Sites (.edu/.gov)", count: 12, score: 90, color: "#10b981" },
  { name: "News Outlets (Reuters/NYT)", count: 5, score: 70, color: "#3b82f6" },
  { name: "Blogs / Other (.com/.net)", count: 3, score: 50, color: "#f59e0b" },
];

const CLAIMS_DATA = [
  { name: "Verified (>= 2 sources)", value: 24, color: "#10b981" },
  { name: "Contested (contradictory)", value: 4, color: "#ef4444" },
  { name: "Unverified (1 source)", value: 8, color: "#f59e0b" },
];

const CITATION_DENSITY = [
  { section: "Abstract", citations: 2, words: 340, density: "Low" },
  { section: "Introduction", citations: 12, words: 850, density: "High" },
  { section: "Literature Review", citations: 28, words: 1350, density: "High" },
  { section: "Methodology", citations: 8, words: 780, density: "Medium" },
  { section: "Results", citations: 14, words: 1100, density: "High" },
  { section: "Discussion", citations: 10, words: 950, density: "Medium" },
  { section: "Conclusion", citations: 4, words: 520, density: "Low" },
];

const ITERATION_PROGRESS = [
  { iteration: "Initial Draft", wordCount: 4200, score: 72, density: 4.8 },
  { iteration: "Refinement 1", wordCount: 5800, score: 81, density: 6.2 },
  { iteration: "Refinement 2", wordCount: 6850, score: 88, density: 8.5 },
];

export default function EvaluationsPage() {
  const [sidebarOpen, setSidebarOpen] = useState(false);

  return (
    <div className="flex h-screen bg-[#030303] text-white overflow-hidden relative">
      {/* Background Decorative Elements */}
      <div className="absolute top-[-10%] left-[-10%] w-[40%] h-[40%] rounded-full bg-primary/10 blur-[120px] pointer-events-none" />
      <div className="absolute bottom-[-10%] right-[-10%] w-[40%] h-[40%] rounded-full bg-accent/10 blur-[120px] pointer-events-none" />

      <Sidebar open={sidebarOpen} onClose={() => setSidebarOpen(false)} />

      <div className="flex-1 flex flex-col overflow-hidden relative z-10">
        <Navbar onMenuClick={() => setSidebarOpen(true)} />

        <main className="flex-1 overflow-auto custom-scrollbar">
          <div className="p-4 md:p-12 max-w-7xl mx-auto space-y-12">
            
            {/* Header */}
            <motion.div
              initial={{ opacity: 0, y: -20 }}
              animate={{ opacity: 1, y: 0 }}
              className="mb-8"
            >
              <h1 className="text-3xl md:text-5xl font-extrabold mb-3 gradient-text">
                Research Quality Dashboard
              </h1>
              <p className="text-white/50 text-lg">
                Monitor reliability scores, claim triangulation percentages, citation densities, and iterative agent refinement metrics.
              </p>
            </motion.div>

            {/* Quick Metrics Grid */}
            <div className="grid grid-cols-1 md:grid-cols-4 gap-6">
              {[
                { title: "Avg Source Reliability", val: "88.2%", desc: "Publication-grade peer verified", icon: Shield, color: "text-indigo-400" },
                { title: "Triangulation Ratio", val: "75.0%", desc: "Backed by >= 2 sources", icon: CheckCircle, color: "text-emerald-400" },
                { title: "Audited Claims", val: "36", desc: "Verbatim statistical check", icon: Activity, color: "text-blue-400" },
                { title: "Critic Quality Index", val: "88.0 / 100", desc: "Passed rubric threshold >= 85", icon: Award, color: "text-amber-400" }
              ].map((m, idx) => (
                <motion.div
                  key={idx}
                  initial={{ opacity: 0, y: 20 }}
                  animate={{ opacity: 1, y: 0 }}
                  transition={{ delay: idx * 0.05 }}
                  className="p-6 glass rounded-2xl border border-white/5 shadow-xl relative overflow-hidden"
                >
                  <div className="absolute top-0 left-0 w-full h-1 bg-gradient-to-r from-primary to-accent opacity-20" />
                  <div className="flex justify-between items-start mb-4">
                    <p className="text-xs uppercase font-bold text-white/40 tracking-widest">{m.title}</p>
                    <m.icon size={20} className={m.color} />
                  </div>
                  <h3 className="text-3xl font-black text-white mb-2">{m.val}</h3>
                  <p className="text-xs text-white/30">{m.desc}</p>
                </motion.div>
              ))}
            </div>

            {/* Charts Grid */}
            <div className="grid grid-cols-1 lg:grid-cols-2 gap-8">
              
              {/* Reliability Distribution Bar Chart */}
              <motion.div
                initial={{ opacity: 0, scale: 0.98 }}
                animate={{ opacity: 1, scale: 1 }}
                className="glass p-8 rounded-[2rem] border border-white/5"
              >
                <h3 className="text-lg font-bold text-white mb-6">Source Reliability Scores</h3>
                <div className="h-72">
                  <ResponsiveContainer width="100%" height="100%">
                    <BarChart data={RELIABILITY_DATA}>
                      <XAxis dataKey="name" stroke="rgba(255,255,255,0.4)" fontSize={9} />
                      <YAxis stroke="rgba(255,255,255,0.4)" fontSize={9} />
                      <Tooltip 
                        contentStyle={{ backgroundColor: "#0f0f0f", border: "1px solid rgba(255,255,255,0.1)" }}
                        labelStyle={{ color: "#fff" }}
                      />
                      <Bar dataKey="score" fill="#6366f1" radius={[8, 8, 0, 0]}>
                        {RELIABILITY_DATA.map((entry, index) => (
                          <Cell key={`cell-${index}`} fill={entry.color} />
                        ))}
                      </Bar>
                    </BarChart>
                  </ResponsiveContainer>
                </div>
              </motion.div>

              {/* Claims Donut Chart */}
              <motion.div
                initial={{ opacity: 0, scale: 0.98 }}
                animate={{ opacity: 1, scale: 1 }}
                className="glass p-8 rounded-[2rem] border border-white/5"
              >
                <h3 className="text-lg font-bold text-white mb-6">Factual Claims Classification</h3>
                <div className="h-72 flex flex-col md:flex-row items-center justify-between gap-6">
                  <div className="w-full md:w-1/2 h-full">
                    <ResponsiveContainer width="100%" height="100%">
                      <PieChart>
                        <Pie
                          data={CLAIMS_DATA}
                          cx="50%"
                          cy="50%"
                          innerRadius={60}
                          outerRadius={80}
                          paddingAngle={5}
                          dataKey="value"
                        >
                          {CLAIMS_DATA.map((entry, index) => (
                            <Cell key={`cell-${index}`} fill={entry.color} />
                          ))}
                        </Pie>
                        <Tooltip contentStyle={{ backgroundColor: "#0f0f0f", border: "1px solid rgba(255,255,255,0.1)" }} />
                      </PieChart>
                    </ResponsiveContainer>
                  </div>
                  <div className="w-full md:w-1/2 space-y-4">
                    {CLAIMS_DATA.map((entry, idx) => (
                      <div key={idx} className="flex items-center gap-3">
                        <div className="w-3.5 h-3.5 rounded-full" style={{ backgroundColor: entry.color }} />
                        <div>
                          <p className="text-xs text-white/60 font-semibold">{entry.name}</p>
                          <p className="text-lg font-black text-white">{entry.value} Claims</p>
                        </div>
                      </div>
                    ))}
                  </div>
                </div>
              </motion.div>

              {/* Citation Thermal Density Map (Responsive Custom Grid) */}
              <motion.div
                initial={{ opacity: 0, scale: 0.98 }}
                animate={{ opacity: 1, scale: 1 }}
                className="glass p-8 rounded-[2rem] border border-white/5"
              >
                <h3 className="text-lg font-bold text-white mb-6">Citation Density Map</h3>
                <div className="space-y-4">
                  {CITATION_DENSITY.map((sec, idx) => {
                    const densityColor = 
                      sec.density === "High" ? "bg-emerald-500/20 text-emerald-400 border-emerald-500/30" :
                      sec.density === "Medium" ? "bg-indigo-500/20 text-indigo-400 border-indigo-500/30" :
                      "bg-amber-500/20 text-amber-400 border-amber-500/30";
                      
                    return (
                      <div key={idx} className="flex items-center justify-between p-4 rounded-xl bg-white/5 border border-white/10">
                        <div className="space-y-1">
                          <p className="text-sm font-bold text-white">{sec.section}</p>
                          <p className="text-[10px] text-white/30 uppercase tracking-widest font-black">
                            {sec.citations} Citations | {sec.words} Words
                          </p>
                        </div>
                        <span className={`px-4 py-1.5 rounded-full border text-xs font-black uppercase tracking-wider ${densityColor}`}>
                          {sec.density} Density
                        </span>
                      </div>
                    );
                  })}
                </div>
              </motion.div>

              {/* Iterative Quality Progression Graph */}
              <motion.div
                initial={{ opacity: 0, scale: 0.98 }}
                animate={{ opacity: 1, scale: 1 }}
                className="glass p-8 rounded-[2rem] border border-white/5"
              >
                <h3 className="text-lg font-bold text-white mb-6">Iterative Quality Trajectory</h3>
                <div className="h-72">
                  <ResponsiveContainer width="100%" height="100%">
                    <AreaChart data={ITERATION_PROGRESS}>
                      <defs>
                        <linearGradient id="colorScore" x1="0" y1="0" x2="0" y2="1">
                          <stop offset="5%" stopColor="#6366f1" stopOpacity={0.4}/>
                          <stop offset="95%" stopColor="#6366f1" stopOpacity={0}/>
                        </linearGradient>
                      </defs>
                      <XAxis dataKey="iteration" stroke="rgba(255,255,255,0.4)" fontSize={9} />
                      <YAxis stroke="rgba(255,255,255,0.4)" fontSize={9} />
                      <Tooltip contentStyle={{ backgroundColor: "#0f0f0f", border: "1px solid rgba(255,255,255,0.1)" }} />
                      <Area type="monotone" dataKey="score" stroke="#6366f1" fillOpacity={1} fill="url(#colorScore)" strokeWidth={2} />
                      <Line type="monotone" dataKey="density" stroke="#10b981" strokeWidth={2} />
                    </AreaChart>
                  </ResponsiveContainer>
                </div>
              </motion.div>

            </div>

          </div>
        </main>
      </div>
    </div>
  );
}
