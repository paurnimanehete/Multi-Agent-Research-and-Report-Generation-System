"use client";

import { useState } from "react";
import { motion, AnimatePresence } from "framer-motion";
import { 
  Search, Send, Loader2, History, AlertCircle, Sparkles, 
  Activity, ChevronRight, Sliders, ChevronDown, BookOpen, Layers, Check,
  Trash2
} from "lucide-react";
import { Sidebar } from "@/components/dashboard/sidebar";
import { Navbar } from "@/components/dashboard/navbar";
import { Button } from "@/components/ui/button";
import { useResearch } from "@/hooks/use-research";
import { PipelineStatus } from "@/components/common/pipeline-status";
import { LogPanel } from "@/components/common/log-panel";
import { TelemetryStatus } from "@/components/common/telemetry-status";
import { Badge } from "@/components/ui/badge";
import { useTasks } from "@/hooks/use-tasks";
import Link from "next/link";

export default function ResearchPage() {
  const [sidebarOpen, setSidebarOpen] = useState(false);
  const [query, setQuery] = useState("");
  const [showConfig, setShowConfig] = useState(false);

  // Configuration settings
  const [targetWordCount, setTargetWordCount] = useState(7500);
  const [citationStyle, setCitationStyle] = useState("apa7");
  const [reportType, setReportType] = useState("academic");
  const [includeAppendices, setIncludeAppendices] = useState(true);
  const [includeTrace, setIncludeTrace] = useState(true);
  const [includeTables, setIncludeTables] = useState(true);

  const { taskId, task, submitResearch, isLoading, error } = useResearch();
  const { tasks: historyTasks, deleteTask } = useTasks();

  const handleDeleteTask = async (id: string) => {
    if (!confirm("Are you sure you want to remove this research task?")) return;
    try {
      await deleteTask(id);
    } catch (err) {
      console.error("Failed to delete task:", err);
    }
  };

  const handleStartResearch = () => {
    if (!query.trim()) return;
    submitResearch(query, targetWordCount, citationStyle, reportType);
  };

  return (
    <div className="flex h-screen bg-[#030303] text-white overflow-hidden relative">
      {/* Background Decorative Elements */}
      <div className="absolute top-[-10%] left-[-10%] w-[40%] h-[40%] rounded-full bg-primary/10 blur-[120px] pointer-events-none" />
      <div className="absolute bottom-[-10%] right-[-10%] w-[40%] h-[40%] rounded-full bg-accent/10 blur-[120px] pointer-events-none" />

      <Sidebar open={sidebarOpen} onClose={() => setSidebarOpen(false)} />

      <div className="flex-1 flex flex-col overflow-hidden relative z-10">
        <Navbar onMenuClick={() => setSidebarOpen(true)} />

        <main className="flex-1 overflow-auto custom-scrollbar">
          <div className="p-4 md:p-12 max-w-6xl mx-auto">
            {/* Header */}
            <motion.div
              initial={{ opacity: 0, y: -20 }}
              animate={{ opacity: 1, y: 0 }}
              className="mb-12 text-center"
            >
              <div className="inline-flex items-center gap-2 px-3 py-1 rounded-full bg-primary/10 border border-primary/20 text-primary text-xs font-bold uppercase tracking-wider mb-4">
                <Sparkles size={14} />
                Next-Gen Research Intelligence
              </div>
              <h1 className="text-4xl md:text-6xl font-extrabold mb-4 tracking-tight leading-tight">
                AI Research <span className="text-primary italic">Swarm</span>
              </h1>
              <p className="text-white/50 max-w-2xl mx-auto text-lg">
                Orchestrate a team of specialized academic AI agents to execute comprehensive literature synthesis, 
                claim triangulation, and multi-agent report generation.
              </p>
            </motion.div>

            {/* Input Section with sliding drawer toggle */}
            <motion.div
              initial={{ opacity: 0, scale: 0.98 }}
              animate={{ opacity: 1, scale: 1 }}
              className="glass p-8 rounded-[2rem] border border-white/5 mb-12 shadow-2xl relative overflow-hidden"
            >
              <div className="absolute top-0 left-0 w-full h-1 bg-gradient-to-r from-primary via-accent to-secondary opacity-50" />
              
              <div className="flex flex-col gap-6 relative z-10">
                {/* Prompt search line */}
                <div className="flex flex-col md:flex-row gap-4">
                  <div className="relative flex-1 group">
                    <Search className="absolute left-5 top-1/2 -translate-y-1/2 text-white/20 group-focus-within:text-primary transition-colors" size={22} />
                    <input
                      type="text"
                      placeholder="Describe your research objective (e.g. Breakdowns in room-temperature superconductors)..."
                      className="w-full bg-white/5 border border-white/10 rounded-2xl py-5 pl-14 pr-6 text-xl focus:outline-none focus:border-primary/50 focus:bg-white/[0.08] transition-all placeholder:text-white/20"
                      value={query}
                      onChange={(e) => setQuery(e.target.value)}
                      disabled={isLoading || (taskId !== null && task?.status !== 'completed' && task?.status !== 'failed')}
                    />
                  </div>
                  
                  {/* Sliding panel settings toggle */}
                  <Button 
                    variant="outline"
                    className="h-auto py-5 px-6 rounded-2xl border-white/10 hover:bg-white/5 gap-2 font-bold text-sm"
                    onClick={() => setShowConfig(!showConfig)}
                  >
                    <Sliders size={18} className="text-primary" />
                    Configure Swarm
                  </Button>

                  <Button
                    size="lg"
                    className="px-10 gap-3 bg-white text-black hover:bg-white/90 rounded-2xl h-auto py-5 text-lg font-bold shadow-[0_0_20px_rgba(255,255,255,0.2)] transition-transform active:scale-95"
                    onClick={handleStartResearch}
                    disabled={isLoading || !query.trim() || (taskId !== null && task?.status !== 'completed' && task?.status !== 'failed')}
                  >
                    {isLoading ? <Loader2 className="animate-spin" /> : <Send size={20} />}
                    Launch Swarm
                  </Button>
                </div>

                {/* Sliding Configuration Drawer Panel */}
                <AnimatePresence>
                  {showConfig && (
                    <motion.div
                      initial={{ opacity: 0, height: 0 }}
                      animate={{ opacity: 1, height: "auto" }}
                      exit={{ opacity: 0, height: 0 }}
                      transition={{ duration: 0.3 }}
                      className="border-t border-white/5 pt-6 grid grid-cols-1 md:grid-cols-3 gap-8 overflow-hidden"
                    >
                      {/* Target word count slider */}
                      <div className="space-y-3">
                        <div className="flex justify-between items-center text-xs font-bold uppercase tracking-widest text-white/40">
                          <span>Target Word Count</span>
                          <span className="text-primary font-black">{targetWordCount.toLocaleString()} words</span>
                        </div>
                        <input 
                          type="range" 
                          min={5000} 
                          max={10000} 
                          step={500}
                          value={targetWordCount}
                          onChange={(e) => setTargetWordCount(Number(e.target.value))}
                          className="w-full accent-primary bg-white/5 h-2 rounded-lg cursor-pointer"
                        />
                        <p className="text-[10px] text-white/30 italic">Determines agents depth and section expansions.</p>
                      </div>

                      {/* Citation style select */}
                      <div className="space-y-3">
                        <label className="text-xs font-bold uppercase tracking-widest text-white/40 block">Citation Style</label>
                        <select 
                          value={citationStyle}
                          onChange={(e) => setCitationStyle(e.target.value)}
                          className="w-full bg-white/5 border border-white/10 rounded-xl px-4 py-3 text-sm focus:outline-none focus:border-primary/50"
                        >
                          <option value="apa7" className="bg-[#0c0c0c]">APA 7th Edition</option>
                          <option value="ieee" className="bg-[#0c0c0c]">IEEE Reference Standard</option>
                          <option value="mla" className="bg-[#0c0c0c]">MLA 9th Edition</option>
                        </select>
                      </div>

                      {/* Format/Report standard */}
                      <div className="space-y-3">
                        <label className="text-xs font-bold uppercase tracking-widest text-white/40 block">Report Outline Format</label>
                        <select 
                          value={reportType}
                          onChange={(e) => setReportType(e.target.value)}
                          className="w-full bg-white/5 border border-white/10 rounded-xl px-4 py-3 text-sm focus:outline-none focus:border-primary/50"
                        >
                          <option value="academic" className="bg-[#0c0c0c]">Academic Journal Paper</option>
                          <option value="review" className="bg-[#0c0c0c]">Literature Review & Synthesis</option>
                          <option value="report" className="bg-[#0c0c0c]">Comprehensive Technical Report</option>
                          <option value="conference" className="bg-[#0c0c0c]">Conference Proceeding</option>
                        </select>
                      </div>

                      {/* Feature Toggles */}
                      <div className="md:col-span-3 flex flex-wrap gap-6 pt-2 border-t border-white/5">
                        <label className="flex items-center gap-3 text-xs text-white/60 cursor-pointer">
                          <input 
                            type="checkbox" 
                            checked={includeAppendices}
                            onChange={(e) => setIncludeAppendices(e.target.checked)}
                            className="w-4 h-4 rounded border-white/10 bg-white/5 text-primary focus:ring-primary/50"
                          />
                          Compile Complete Appendix Bibliography
                        </label>
                        <label className="flex items-center gap-3 text-xs text-white/60 cursor-pointer">
                          <input 
                            type="checkbox" 
                            checked={includeTrace}
                            onChange={(e) => setIncludeTrace(e.target.checked)}
                            className="w-4 h-4 rounded border-white/10 bg-white/5 text-primary focus:ring-primary/50"
                          />
                          Record Multi-Agent Decision Logs
                        </label>
                        <label className="flex items-center gap-3 text-xs text-white/60 cursor-pointer">
                          <input 
                            type="checkbox" 
                            checked={includeTables}
                            onChange={(e) => setIncludeTables(e.target.checked)}
                            className="w-4 h-4 rounded border-white/10 bg-white/5 text-primary focus:ring-primary/50"
                          />
                          Generate Statistical Comparison Tables
                        </label>
                      </div>

                    </motion.div>
                  )}
                </AnimatePresence>
              </div>

              {error && (
                <motion.div 
                  initial={{ opacity: 0, height: 0 }}
                  animate={{ opacity: 1, height: 'auto' }}
                  className="mt-6 flex items-center gap-3 p-4 rounded-xl bg-red-500/10 border border-red-500/20 text-red-400 text-sm"
                >
                  <AlertCircle size={18} />
                  {error}
                </motion.div>
              )}
            </motion.div>

            <AnimatePresence mode="wait">
              {taskId ? (
                <motion.div
                  key="active-task"
                  initial={{ opacity: 0, y: 20 }}
                  animate={{ opacity: 1, y: 0 }}
                  exit={{ opacity: 0, y: -20 }}
                  className="space-y-10"
                >
                  {/* Task Metadata */}
                  <div className="flex items-center justify-between p-4 glass rounded-2xl border border-white/5">
                    <div className="flex items-center gap-4">
                      <div className="w-12 h-12 rounded-xl bg-primary/20 flex items-center justify-center">
                        <Activity className="text-primary animate-pulse" size={24} />
                      </div>
                      <div>
                        <div className="flex items-center gap-2 mb-1">
                          <span className="text-xs text-white/40 uppercase font-bold tracking-widest">Active Mission</span>
                          <Badge variant="outline" className="bg-primary/10 text-primary border-primary/20 uppercase text-[10px]">
                            {task?.status || "Initializing"}
                          </Badge>
                        </div>
                        <h2 className="font-mono text-sm text-white/70">{taskId}</h2>
                      </div>
                    </div>
                    {task?.iteration_count !== undefined && (
                      <div className="text-right">
                        <p className="text-[10px] text-white/40 uppercase font-bold mb-1">Refinement Cycles</p>
                        <p className="text-2xl font-black text-accent">{task.iteration_count}</p>
                      </div>
                    )}
                  </div>
                  
                  {/* Real-time agent swarm telemetry */}
                  <TelemetryStatus logs={task?.execution_logs || []} />

                  {/* Pipeline Visualization */}
                  <div className="py-10">
                    <PipelineStatus logs={task?.execution_logs || []} />
                  </div>

                  {/* Log Panel */}
                  <div className="grid gap-6">
                    <LogPanel logs={task?.execution_logs || []} />
                  </div>

                  {task?.status === "completed" && (
                    <motion.div 
                      initial={{ scale: 0.9, opacity: 0 }}
                      animate={{ scale: 1, opacity: 1 }}
                      className="p-10 rounded-[2rem] bg-gradient-to-br from-green-500/10 to-emerald-500/5 border border-green-500/20 text-center relative overflow-hidden"
                    >
                      <div className="absolute top-0 left-0 w-full h-full bg-[radial-gradient(circle_at_center,_var(--tw-gradient-from)_0%,_transparent_70%)] opacity-20" />
                      <h3 className="text-3xl font-bold text-green-400 mb-6 relative z-10">Intelligence Report Ready</h3>
                      <Link href={`/reports/${taskId}`} className="relative z-10 inline-block">
                        <Button size="lg" className="bg-green-500 hover:bg-green-600 text-white gap-3 px-8 rounded-xl h-14 font-bold shadow-lg shadow-green-500/20">
                          Access Knowledge Base
                          <ChevronRight size={20} />
                        </Button>
                      </Link>
                    </motion.div>
                  )}
                </motion.div>
              ) : (
                <motion.div
                  key="history"
                  initial={{ opacity: 0 }}
                  animate={{ opacity: 1 }}
                  className="space-y-6"
                >
                  <div className="flex items-center justify-between mb-2">
                    <div className="flex items-center gap-3 text-white/60">
                      <History size={20} />
                      <h2 className="font-bold uppercase tracking-[0.2em] text-xs">Recent Intelligence</h2>
                    </div>
                  </div>
                  
                  <div className="grid gap-4">
                    {historyTasks.length > 0 ? (
                      historyTasks.slice(0, 5).map((t, idx) => (
                        <Link key={t.task_id} href={t.status === 'completed' ? `/reports/${t.task_id}` : '#'}>
                          <motion.div 
                            initial={{ opacity: 0, x: -10 }}
                            animate={{ opacity: 1, x: 0 }}
                            transition={{ delay: idx * 0.05 }}
                            className="p-5 premium-card flex items-center justify-between group relative overflow-hidden"
                          >
                            <div className="flex-1 min-w-0 pr-4">
                              <p className="font-semibold text-lg truncate group-hover:text-primary transition-colors">{t.query}</p>
                              <p className="text-[10px] text-white/20 font-mono mt-1 uppercase tracking-widest">{t.task_id}</p>
                            </div>
                            <div className="flex items-center gap-4 relative z-10">
                              <Badge variant="outline" className={`px-4 py-1 rounded-full uppercase text-[10px] tracking-widest ${
                                t.status === 'completed' ? 'bg-green-500/10 text-green-400 border-green-500/20' :
                                t.status === 'failed' ? 'bg-red-500/10 text-red-400 border-red-500/20' :
                                'bg-primary/10 text-primary border-primary/20 animate-pulse'
                              }`}>
                                {t.status}
                              </Badge>
                              <button
                                onClick={(e) => {
                                  e.preventDefault();
                                  e.stopPropagation();
                                  handleDeleteTask(t.task_id);
                                }}
                                className="p-2 text-white/40 hover:text-red-400 hover:bg-red-500/10 rounded-xl transition-all duration-300 cursor-pointer"
                                title="Remove task history"
                              >
                                <Trash2 size={16} />
                              </button>
                            </div>
                          </motion.div>
                        </Link>
                      ))
                    ) : (
                      <div className="py-20 text-center glass border-dashed border-white/5 rounded-[2rem]">
                        <div className="w-16 h-16 rounded-full bg-white/5 flex items-center justify-center mx-auto mb-4">
                          <History className="text-white/10" size={32} />
                        </div>
                        <p className="text-white/20 font-medium">No intelligence history available yet.</p>
                      </div>
                    )}
                  </div>
                </motion.div>
              )}
            </AnimatePresence>
          </div>
        </main>
      </div>
    </div>
  );
}
