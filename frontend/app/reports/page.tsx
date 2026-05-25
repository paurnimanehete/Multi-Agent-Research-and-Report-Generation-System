"use client";

import { useState } from "react";
import { motion } from "framer-motion";
import { FileText, Calendar, Eye, Download, Search, Sparkles, Filter, MoreVertical, Trash2 } from "lucide-react";
import { Sidebar } from "@/components/dashboard/sidebar";
import { Navbar } from "@/components/dashboard/navbar";
import { Button } from "@/components/ui/button";
import { Badge } from "@/components/ui/badge";
import { useTasks } from "@/hooks/use-tasks";
import Link from "next/link";
import { toast } from "sonner";
import { api } from "@/lib/api";

export default function ReportsPage() {
  const [sidebarOpen, setSidebarOpen] = useState(false);
  const [searchTerm, setSearchTerm] = useState("");
  const { tasks, isLoading, refresh } = useTasks();
  const [isDeleting, setIsDeleting] = useState<string | null>(null);

  const handleDeleteTask = async (taskId: string) => {
    if (!confirm("Are you sure you want to remove this report?")) return;
    try {
      setIsDeleting(taskId);
      await api.deleteTask(taskId);
      toast.success("Report deleted successfully");
      refresh();
    } catch (err: any) {
      toast.error("Failed to delete task: " + err.message);
    } finally {
      setIsDeleting(null);
    }
  };

  const handleExport = (taskId: string) => {
    const apiBaseUrl = process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000";
    window.open(`${apiBaseUrl}/api/v1/chat/download-pdf/${taskId}`, '_blank');
  };

  const filteredTasks = tasks.filter(t => 
    t.query.toLowerCase().includes(searchTerm.toLowerCase()) ||
    t.task_id.toLowerCase().includes(searchTerm.toLowerCase())
  );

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
            <div className="flex flex-col md:flex-row md:items-end justify-between gap-6 mb-12">
              <motion.div initial={{ opacity: 0, y: -20 }} animate={{ opacity: 1, y: 0 }}>
                <div className="flex items-center gap-2 mb-4">
                  <div className="w-8 h-8 rounded-lg bg-primary/20 flex items-center justify-center">
                    <Sparkles size={18} className="text-primary" />
                  </div>
                  <span className="text-xs font-black uppercase tracking-[0.2em] text-white/30">Intelligence Archives</span>
                </div>
                <h1 className="text-4xl md:text-5xl font-black mb-3 tracking-tighter">Knowledge <span className="text-primary">Base</span></h1>
                <p className="text-white/40 text-lg">Centralized repository of all generated intelligence reports.</p>
              </motion.div>

              <div className="flex gap-3">
                <div className="relative w-full md:w-80 group">
                  <Search className="absolute left-4 top-1/2 -translate-y-1/2 text-white/20 group-focus-within:text-primary transition-colors" size={20} />
                  <input
                    type="text"
                    placeholder="Search archives..."
                    className="w-full bg-white/5 border border-white/10 rounded-2xl py-3 pl-12 pr-4 focus:outline-none focus:border-primary/50 focus:bg-white/[0.08] transition-all placeholder:text-white/20 text-sm"
                    value={searchTerm}
                    onChange={(e) => setSearchTerm(e.target.value)}
                  />
                </div>
                <Button variant="outline" className="rounded-2xl border-white/10 bg-white/5 hover:bg-white/10 h-auto py-3 px-4">
                  <Filter size={20} />
                </Button>
              </div>
            </div>

            {/* Reports Grid */}
            {isLoading ? (
              <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-8">
                {[1, 2, 3, 4, 5, 6].map(i => (
                  <div key={i} className="h-72 glass rounded-[2rem] border border-white/5 animate-pulse" />
                ))}
              </div>
            ) : filteredTasks.length > 0 ? (
              <motion.div initial={{ opacity: 0 }} animate={{ opacity: 1 }} className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-8">
                {filteredTasks.map((task, i) => (
                  <motion.div
                    key={task.task_id}
                    initial={{ opacity: 0, y: 20 }}
                    animate={{ opacity: 1, y: 0 }}
                    transition={{ delay: i * 0.05 }}
                    className="p-8 premium-card flex flex-col relative group overflow-hidden"
                  >
                    <div className="absolute top-0 right-0 p-4 opacity-0 group-hover:opacity-100 transition-all duration-300 z-20">
                      <Button
                        variant="ghost"
                        size="icon"
                        className="text-white/40 hover:text-red-400 hover:bg-red-500/10 rounded-xl w-8 h-8 transition-colors cursor-pointer"
                        disabled={isDeleting === task.task_id}
                        onClick={(e) => {
                          e.preventDefault();
                          e.stopPropagation();
                          handleDeleteTask(task.task_id);
                        }}
                      >
                        <Trash2 size={16} />
                      </Button>
                    </div>
                    
                    <div className="flex items-start justify-between mb-6">
                      <div className="w-14 h-14 rounded-2xl bg-gradient-to-br from-primary/20 to-accent/20 flex items-center justify-center group-hover:scale-110 transition-transform">
                        <FileText className="text-primary" size={28} />
                      </div>
                      <Badge
                        variant="outline"
                        className={`text-[10px] font-black uppercase tracking-widest px-3 py-1 rounded-full ${
                          task.status === 'completed' ? 'bg-green-500/10 text-green-400 border-green-500/20' :
                          task.status === 'failed' ? 'bg-red-500/10 text-red-400 border-red-500/20' :
                          'bg-primary/10 text-primary border-primary/20'
                        }`}
                      >
                        {task.status}
                      </Badge>
                    </div>

                    <h3 className="text-xl font-bold mb-4 text-white group-hover:text-primary transition-colors flex-1 line-clamp-3 leading-tight tracking-tight">
                      {task.query}
                    </h3>

                    <div className="space-y-3 mb-8 pt-6 border-t border-white/5 text-[10px] font-bold uppercase tracking-widest text-white/20">
                      <div className="flex items-center gap-3">
                        <Calendar size={14} className="text-white/10" />
                        Task ID: <span className="font-mono text-white/40">{task.task_id.slice(0, 12)}...</span>
                      </div>
                      <div className="flex items-center gap-3">
                        <Eye size={14} className="text-white/10" />
                        Iterations: <span className="text-accent">{task.iteration_count} Cycles</span>
                      </div>
                    </div>

                    <div className="flex gap-4">
                      <Link href={`/reports/${task.task_id}`} className="flex-1">
                        <Button
                          variant="outline"
                          className="w-full gap-2 rounded-xl border-white/10 bg-white/5 hover:bg-primary hover:text-white hover:border-primary transition-all font-bold text-xs"
                          disabled={task.status !== 'completed'}
                        >
                          <Eye size={16} />
                          Review
                        </Button>
                      </Link>
                      <Button
                        className="flex-1 gap-2 bg-white text-black hover:bg-white/90 rounded-xl font-bold text-xs shadow-lg shadow-white/5 cursor-pointer"
                        disabled={task.status !== 'completed'}
                        onClick={(e) => {
                          e.preventDefault();
                          e.stopPropagation();
                          handleExport(task.task_id);
                        }}
                      >
                        <Download size={16} />
                        Export
                      </Button>
                    </div>
                  </motion.div>
                ))}
              </motion.div>
            ) : (
              <div className="text-center py-32 glass border-2 border-dashed border-white/5 rounded-[3rem]">
                <div className="mb-6 inline-block p-6 rounded-3xl bg-white/5">
                  <FileText size={64} className="text-white/10" />
                </div>
                <h3 className="text-2xl font-bold mb-2">No Reports Found</h3>
                <p className="text-white/20 font-medium mb-8">Start a new research project to populate your archives.</p>
                <Link href="/research">
                  <Button className="bg-primary hover:bg-primary/90 text-white gap-2 px-8 py-6 rounded-2xl font-bold">
                    Launch New Project
                  </Button>
                </Link>
              </div>
            )}
          </div>
        </main>
      </div>
    </div>
  );
}
