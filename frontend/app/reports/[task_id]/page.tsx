"use client";

import { useState, useEffect } from "react";
import { useParams, useRouter } from "next/navigation";
import { motion, AnimatePresence } from "framer-motion";
import { 
  ChevronLeft, Download, Share2, ShieldCheck, Info, ListFilter, 
  Sparkles, FileText, Calendar, Clock, Trophy, BookOpen, Layers, BarChart2 
} from "lucide-react";
import { Sidebar } from "@/components/dashboard/sidebar";
import { Navbar } from "@/components/dashboard/navbar";
import { Button } from "@/components/ui/button";
import { api } from "@/lib/api";
import { FinalReport } from "@/lib/types";
import { MarkdownViewer } from "@/components/common/markdown-viewer";
import { Badge } from "@/components/ui/badge";
import Link from "next/link";
import { 
  ResponsiveContainer, RadarChart, PolarGrid, PolarAngleAxis, PolarRadiusAxis, Radar 
} from "recharts";

import { ReportSections } from "@/components/reports/ReportSections";
import { Chatbot } from "@/components/chat/Chatbot";
import { VersionHistory } from "@/components/reports/VersionHistory";

// Targets per section
const SECTION_TARGETS: Record<string, number> = {
  abstract: 300,
  introduction: 800,
  literature_review: 1200,
  research_questions: 200,
  methodology: 700,
  results: 1000,
  discussion: 900,
  limitations: 400,
  future_research: 400,
  conclusion: 500,
};

export default function ReportDetailPage() {
  const params = useParams();
  const taskId = params.task_id as string;
  const [sidebarOpen, setSidebarOpen] = useState(false);
  const [report, setReport] = useState<FinalReport | null>(null);
  const [isLoading, setIsLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [activeTab, setActiveTab] = useState<"report" | "chat">("report");
  
  // Export Settings
  const [exportFormat, setExportFormat] = useState<"pdf_journal" | "pdf_simple" | "docx">("pdf_journal");
  const [citationStyle, setCitationStyle] = useState<"apa7" | "ieee" | "mla">("apa7");
  const [includeAppendices, setIncludeAppendices] = useState(true);
  const [includeTrace, setIncludeTrace] = useState(true);

  const fetchReport = async () => {
    try {
      const data = await api.getReport(taskId);
      setReport(data);
    } catch (err: any) {
      setError(err.message);
    } finally {
      setIsLoading(false);
    }
  };

  useEffect(() => {
    if (!taskId) return;
    fetchReport();
  }, [taskId]);

  const handleExport = () => {
    const isDocx = exportFormat === "docx";
    const apiStyle = citationStyle;
    const appendParam = `?citation_style=${apiStyle}&include_appendices=${includeAppendices}&include_agent_trace=${includeTrace}`;
    
    const baseUrl = process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000";
    let url = "";
    
    if (isDocx) {
      url = `${baseUrl}/api/v1/chat/download-docx/${taskId}${appendParam}`;
    } else {
      const formatType = exportFormat === "pdf_journal" ? "journal" : "simple";
      url = `${baseUrl}/api/v1/chat/download-pdf/${taskId}${appendParam}&format=${formatType}`;
    }
    
    const link = document.createElement("a");
    link.href = url;
    link.setAttribute("download", "");
    document.body.appendChild(link);
    link.click();
    document.body.removeChild(link);
  };

  // Format Radar Data
  const getRadarData = () => {
    if (!report || !report.confidence_scores) return [];
    return Object.entries(report.confidence_scores).map(([key, val]) => {
      // Convert snake_case to Title Case
      const label = key
        .split("_")
        .map((w) => w.charAt(0).toUpperCase() + w.slice(1))
        .join(" ");
      return {
        subject: label,
        score: val,
        fullMark: 100,
      };
    });
  };

  const getProgressBarColor = (current: number, target: number) => {
    const pct = (current / target) * 100;
    if (pct >= 100) return "bg-green-500";
    if (pct >= 75) return "bg-yellow-500";
    return "bg-orange-500";
  };

  return (
    <div className="flex h-screen bg-[#030303] text-white overflow-hidden relative">
      {/* Background Decorative Elements */}
      <div className="absolute top-[-5%] left-[-5%] w-[30%] h-[30%] rounded-full bg-primary/5 blur-[100px] pointer-events-none" />
      <div className="absolute bottom-[-5%] right-[-5%] w-[30%] h-[30%] rounded-full bg-accent/5 blur-[100px] pointer-events-none" />

      <Sidebar open={sidebarOpen} onClose={() => setSidebarOpen(false)} />

      <div className="flex-1 flex flex-col overflow-hidden relative z-10">
        <Navbar onMenuClick={() => setSidebarOpen(true)} />

        <main className="flex-1 overflow-auto custom-scrollbar">
          <div className="max-w-[1600px] mx-auto p-6 md:p-10">
            {/* Navigation & Actions */}
            <div className="flex flex-col md:flex-row md:items-center justify-between gap-6 mb-10">
              <Link href="/research">
                <Button variant="ghost" className="gap-2 text-white/40 hover:text-white hover:bg-white/5 rounded-xl px-4 py-6 font-bold text-sm">
                  <ChevronLeft size={20} /> Back to Swarm Panel
                </Button>
              </Link>
              <div className="flex items-center gap-3">
                <div className="flex bg-white/5 p-1 rounded-2xl mr-4">
                  <Button 
                    variant={activeTab === 'report' ? 'secondary' : 'ghost'} 
                    size="sm" 
                    className="rounded-xl px-6"
                    onClick={() => setActiveTab('report')}
                  >
                    Report Document
                  </Button>
                  <Button 
                    variant={activeTab === 'chat' ? 'secondary' : 'ghost'} 
                    size="sm" 
                    className="rounded-xl px-6"
                    onClick={() => setActiveTab('chat')}
                  >
                    AI Swarm Chat
                  </Button>
                </div>
              </div>
            </div>

            {isLoading ? (
              <div className="space-y-8">
                <div className="h-16 w-3/4 bg-white/5 rounded-2xl animate-pulse" />
                <div className="grid grid-cols-1 lg:grid-cols-4 gap-8">
                  <div className="lg:col-span-3 h-[600px] bg-white/5 rounded-[2.5rem] animate-pulse" />
                  <div className="space-y-6">
                    <div className="h-48 bg-white/5 rounded-2xl animate-pulse" />
                    <div className="h-64 bg-white/5 rounded-2xl animate-pulse" />
                  </div>
                </div>
              </div>
            ) : error ? (
              <div className="text-center py-32 glass rounded-[3rem] border-red-500/10">
                <div className="w-20 h-20 rounded-full bg-red-500/10 flex items-center justify-center mx-auto mb-6">
                  <Info size={40} className="text-red-500" />
                </div>
                <h2 className="text-3xl font-bold mb-3">Academic Report Unavailable</h2>
                <p className="text-white/30 max-w-md mx-auto">{error}</p>
                <Link href="/research" className="mt-8 inline-block">
                  <Button variant="link" className="text-primary font-bold">Return to Dashboard</Button>
                </Link>
              </div>
            ) : report ? (
              <div className="grid grid-cols-1 lg:grid-cols-12 gap-10">
                {/* Main Content Area */}
                <motion.div 
                  initial={{ opacity: 0, x: -20 }}
                  animate={{ opacity: 1, x: 0 }}
                  className="lg:col-span-8"
                >
                  <div className="glass p-8 md:p-12 rounded-[2.5rem] border border-white/5 relative overflow-hidden min-h-[800px]">
                    <div className="absolute top-0 left-0 w-full h-1 bg-gradient-to-r from-primary via-accent to-secondary opacity-30" />
                    
                    {report.sections ? (
                      <ReportSections sections={report.sections} />
                    ) : (
                      <div className="prose-container">
                        <MarkdownViewer content={report.report} />
                      </div>
                    )}
                  </div>
                </motion.div>

                {/* Sidebar area (Chat + Quality Metrics + Export Panel) */}
                <motion.div 
                  initial={{ opacity: 0, x: 20 }}
                  animate={{ opacity: 1, x: 0 }}
                  className="lg:col-span-4 space-y-8"
                >
                  {/* Premium Export Panel */}
                  <div className="glass p-8 rounded-[2rem] border border-white/5 space-y-6">
                    <h3 className="flex items-center gap-3 font-black text-xs uppercase tracking-widest text-white">
                      <Download size={18} className="text-primary" />
                      Academic Export Compiler
                    </h3>
                    
                    <div className="space-y-4">
                      {/* Format selector */}
                      <div>
                        <label className="text-[10px] uppercase font-bold text-white/40 block mb-2">Compile Format</label>
                        <select 
                          className="w-full bg-white/5 border border-white/10 rounded-xl px-4 py-3 text-sm focus:outline-none focus:border-primary/50"
                          value={exportFormat}
                          onChange={(e) => setExportFormat(e.target.value as any)}
                        >
                          <option value="pdf_journal" className="bg-[#0f0f0f]">Journal A4 PDF (2-Column)</option>
                          <option value="pdf_simple" className="bg-[#0f0f0f]">Standard PDF (1-Column)</option>
                          <option value="docx" className="bg-[#0f0f0f]">MS Word Document (.docx)</option>
                        </select>
                      </div>

                      {/* Citation Style */}
                      <div>
                        <label className="text-[10px] uppercase font-bold text-white/40 block mb-2">Citation Standard</label>
                        <select 
                          className="w-full bg-white/5 border border-white/10 rounded-xl px-4 py-3 text-sm focus:outline-none focus:border-primary/50"
                          value={citationStyle}
                          onChange={(e) => setCitationStyle(e.target.value as any)}
                        >
                          <option value="apa7" className="bg-[#0f0f0f]">APA 7th Edition</option>
                          <option value="ieee" className="bg-[#0f0f0f]">IEEE Reference Standard</option>
                          <option value="mla" className="bg-[#0f0f0f]">MLA 9th Edition</option>
                        </select>
                      </div>

                      {/* Toggle choices */}
                      <div className="flex flex-col gap-2 pt-2">
                        <label className="flex items-center gap-3 text-xs text-white/70 cursor-pointer">
                          <input 
                            type="checkbox" 
                            checked={includeAppendices}
                            onChange={(e) => setIncludeAppendices(e.target.checked)}
                            className="w-4 h-4 rounded border-white/10 bg-white/5 text-primary focus:ring-primary/50"
                          />
                          Include Reference Bibliography & Appendices
                        </label>
                        <label className="flex items-center gap-3 text-xs text-white/70 cursor-pointer">
                          <input 
                            type="checkbox" 
                            checked={includeTrace}
                            onChange={(e) => setIncludeTrace(e.target.checked)}
                            className="w-4 h-4 rounded border-white/10 bg-white/5 text-primary focus:ring-primary/50"
                          />
                          Include AI Agent Decision Telemetry (Appendix C)
                        </label>
                      </div>
                    </div>

                    <Button className="w-full gap-3 bg-white text-black hover:bg-white/90 rounded-xl py-6 font-bold text-sm shadow-xl shadow-white/5" onClick={handleExport}>
                      <Sparkles size={16} /> Compile & Download
                    </Button>
                  </div>

                  {/* Chatbot tab trigger */}
                  {activeTab === 'chat' && (
                    <Chatbot taskId={taskId} onReportUpdated={fetchReport} />
                  )}

                  {/* Recharts Radar Quality Metrics */}
                  {report.confidence_scores && (
                    <div className="glass p-6 rounded-[2rem] border border-white/5">
                      <h3 className="flex items-center gap-3 font-black text-xs uppercase tracking-widest mb-6 text-white">
                        <Trophy size={18} className="text-accent" />
                        Academic Peer-Review Index
                      </h3>
                      
                      <div className="h-64 w-full flex items-center justify-center">
                        <ResponsiveContainer width="100%" height="100%">
                          <RadarChart cx="50%" cy="50%" outerRadius="70%" data={getRadarData()}>
                            <PolarGrid stroke="rgba(255,255,255,0.08)" />
                            <PolarAngleAxis dataKey="subject" stroke="rgba(255,255,255,0.5)" fontSize={7} />
                            <PolarRadiusAxis angle={30} domain={[0, 100]} stroke="rgba(255,255,255,0.15)" fontSize={8} />
                            <Radar
                              name="Rubric Audit"
                              dataKey="score"
                              stroke="#6366f1"
                              fill="#6366f1"
                              fillOpacity={0.25}
                            />
                          </RadarChart>
                        </ResponsiveContainer>
                      </div>
                    </div>
                  )}

                  {/* Word Count Progress Per Section */}
                  {report.word_counts && (
                    <div className="glass p-8 rounded-[2rem] border border-white/5">
                      <h3 className="flex items-center gap-3 font-black text-xs uppercase tracking-widest mb-6 text-white">
                        <Layers size={18} className="text-secondary" />
                        Academic Section Volumes
                      </h3>
                      <div className="space-y-4">
                        {Object.entries(report.word_counts).map(([section, count]) => {
                          const target = SECTION_TARGETS[section] || 200;
                          const label = section
                            .split("_")
                            .map((w) => w.charAt(0).toUpperCase() + w.slice(1))
                            .join(" ");
                          
                          if (section === "title" || section === "appendices" || section === "acknowledgements" || section === "references") return null;

                          return (
                            <div key={section} className="space-y-2">
                              <div className="flex justify-between text-[10px] font-black uppercase tracking-widest">
                                <span className="text-white/40">{label}</span>
                                <span className="text-white/80">
                                  {count} / <span className="text-white/30">{target} words</span>
                                </span>
                              </div>
                              <div className="h-2 bg-white/5 rounded-full overflow-hidden">
                                <motion.div 
                                  initial={{ width: 0 }}
                                  animate={{ width: `${Math.min((count / target) * 100, 100)}%` }}
                                  transition={{ duration: 0.8 }}
                                  className={`h-full ${getProgressBarColor(count, target)}`}
                                />
                              </div>
                            </div>
                          );
                        })}
                      </div>
                    </div>
                  )}

                  {/* Version History */}
                  <VersionHistory taskId={taskId} onVersionSelect={(v) => {
                    setReport({
                      ...report,
                      sections: v.sections,
                      report: "View-only version"
                    });
                  }} />
                </motion.div>
              </div>
            ) : null}
          </div>
        </main>
      </div>
    </div>
  );
}
