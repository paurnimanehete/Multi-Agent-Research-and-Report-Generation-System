"use client";

import { motion } from "framer-motion";
import { Cpu, Zap, Activity, RefreshCw, CheckCircle2, AlertTriangle } from "lucide-react";

interface TelemetryProps {
  logs: string[];
}

export function TelemetryStatus({ logs }: TelemetryProps) {
  // Parse states from execution logs
  const hasQuotaExceeded = logs.some(
    (log) =>
      log.includes("Quota exceeded") ||
      log.includes("429") ||
      log.includes("ResourceExhausted") ||
      log.includes("Primary LLM failed")
  );
  
  const hasFallbackGroq = logs.some((log) => log.includes("fallback with ChatGroq"));
  const hasFallbackOllama = logs.some(
    (log) =>
      log.includes("fallback with ChatOllama") ||
      log.includes("fallback with ChatCommunityOllama") ||
      log.includes("Ollama fallback")
  );
  const hasAnyFallback =
    logs.some((log) => log.includes("fallback") || log.includes("Fallback")) ||
    hasFallbackGroq ||
    hasFallbackOllama;

  const hasRetrying = logs.some(
    (log) =>
      log.includes("Retrying") ||
      log.includes("Please retry") ||
      log.includes("backoff")
  );

  const hasError = logs.some(
    (log) => log.toLowerCase().includes("failed") || log.toLowerCase().includes("error")
  );

  const isCompleted = logs.some((log) => log.includes("completed") || log.includes("Passed"));

  // Gemini State
  let geminiStatus: "active" | "quota_exceeded" | "standby" = "standby";
  if (hasQuotaExceeded) {
    geminiStatus = "quota_exceeded";
  } else if (logs.length > 0) {
    geminiStatus = "active";
  }

  // Fallback State
  let fallbackStatus: "standby" | "active_groq" | "active_ollama" | "active_generic" = "standby";
  if (hasFallbackGroq) {
    fallbackStatus = "active_groq";
  } else if (hasFallbackOllama) {
    fallbackStatus = "active_ollama";
  } else if (hasAnyFallback) {
    fallbackStatus = "active_generic";
  }

  // Resilience Engine State
  let resilienceEngine: "standby" | "optimal" | "failover" | "recovering" | "completed" = "standby";
  if (isCompleted) {
    resilienceEngine = "completed";
  } else if (hasQuotaExceeded || hasAnyFallback) {
    if (logs.some((log) => log.includes("successfully") || log.includes("recovered") || log.includes("recovering"))) {
      resilienceEngine = "recovering";
    } else {
      resilienceEngine = "failover";
    }
  } else if (logs.length > 0) {
    resilienceEngine = "optimal";
  }

  // Retry State
  const retryState: "idle" | "retrying" = hasRetrying && !isCompleted ? "retrying" : "idle";

  return (
    <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4 p-6 glass rounded-[2rem] border border-white/5 shadow-2xl relative overflow-hidden">
      {/* Header border decorator */}
      <div className="absolute top-0 left-0 w-full h-[1px] bg-gradient-to-r from-primary/30 via-accent/30 to-secondary/30" />

      {/* 1. Gemini Indicator */}
      <div className="flex items-center gap-4 p-4 rounded-2xl bg-white/[0.02] border border-white/5 hover:bg-white/[0.04] transition-all">
        <div className={`w-10 h-10 rounded-xl flex items-center justify-center ${
          geminiStatus === "active" ? "bg-emerald-500/10 text-emerald-400" :
          geminiStatus === "quota_exceeded" ? "bg-red-500/10 text-red-400" :
          "bg-white/5 text-white/30"
        }`}>
          <Cpu size={20} className={geminiStatus === "active" ? "animate-pulse" : ""} />
        </div>
        <div className="flex-1 min-w-0">
          <p className="text-[10px] font-black uppercase tracking-wider text-white/30">Gemini (Primary)</p>
          <div className="flex items-center gap-1.5 mt-0.5">
            {geminiStatus === "active" && (
              <>
                <span className="w-1.5 h-1.5 rounded-full bg-emerald-500 animate-ping" />
                <span className="text-xs font-bold text-emerald-400">Active Routing</span>
              </>
            )}
            {geminiStatus === "quota_exceeded" && (
              <>
                <AlertTriangle size={12} className="text-red-400" />
                <span className="text-xs font-bold text-red-400">Quota Exceeded (429)</span>
              </>
            )}
            {geminiStatus === "standby" && (
              <span className="text-xs font-bold text-white/30">Standby Mode</span>
            )}
          </div>
        </div>
      </div>

      {/* 2. Fallback Router */}
      <div className="flex items-center gap-4 p-4 rounded-2xl bg-white/[0.02] border border-white/5 hover:bg-white/[0.04] transition-all">
        <div className={`w-10 h-10 rounded-xl flex items-center justify-center ${
          fallbackStatus !== "standby" ? "bg-amber-500/10 text-amber-400 animate-pulse" : "bg-white/5 text-white/30"
        }`}>
          <Zap size={20} />
        </div>
        <div className="flex-1 min-w-0">
          <p className="text-[10px] font-black uppercase tracking-wider text-white/30">Ollama Fallback</p>
          <div className="flex items-center gap-1.5 mt-0.5">
            {fallbackStatus === "active_groq" && (
              <span className="text-xs font-bold text-amber-400">Groq Failover Active</span>
            )}
            {fallbackStatus === "active_ollama" && (
              <span className="text-xs font-bold text-amber-400">Ollama Local Active</span>
            )}
            {fallbackStatus === "active_generic" && (
              <span className="text-xs font-bold text-amber-400">Swarm Fallback Active</span>
            )}
            {fallbackStatus === "standby" && (
              <span className="text-xs font-bold text-white/30">Standby (Ready)</span>
            )}
          </div>
        </div>
      </div>

      {/* 3. Resilience Engine */}
      <div className="flex items-center gap-4 p-4 rounded-2xl bg-white/[0.02] border border-white/5 hover:bg-white/[0.04] transition-all">
        <div className={`w-10 h-10 rounded-xl flex items-center justify-center ${
          resilienceEngine === "optimal" ? "bg-emerald-500/10 text-emerald-400" :
          resilienceEngine === "failover" ? "bg-amber-500/10 text-amber-400" :
          resilienceEngine === "recovering" ? "bg-blue-500/10 text-blue-400" :
          resilienceEngine === "completed" ? "bg-primary/10 text-primary" :
          "bg-white/5 text-white/30"
        }`}>
          <Activity size={20} className={resilienceEngine !== "standby" && resilienceEngine !== "completed" ? "animate-pulse" : ""} />
        </div>
        <div className="flex-1 min-w-0">
          <p className="text-[10px] font-black uppercase tracking-wider text-white/30">Resilience Engine</p>
          <div className="flex items-center gap-1.5 mt-0.5">
            {resilienceEngine === "optimal" && (
              <span className="text-xs font-bold text-emerald-400">Optimal Performance</span>
            )}
            {resilienceEngine === "failover" && (
              <span className="text-xs font-bold text-amber-400">Fail-Soft Failover</span>
            )}
            {resilienceEngine === "recovering" && (
              <span className="text-xs font-bold text-blue-400">Recovering Pipeline</span>
            )}
            {resilienceEngine === "completed" && (
              <span className="text-xs font-bold text-primary">Task Fully Recovered</span>
            )}
            {resilienceEngine === "standby" && (
              <span className="text-xs font-bold text-white/30">Engine Dormant</span>
            )}
          </div>
        </div>
      </div>

      {/* 4. Tenacity Backoff Retry Monitor */}
      <div className="flex items-center gap-4 p-4 rounded-2xl bg-white/[0.02] border border-white/5 hover:bg-white/[0.04] transition-all">
        <div className={`w-10 h-10 rounded-xl flex items-center justify-center ${
          retryState === "retrying" ? "bg-indigo-500/10 text-indigo-400" : "bg-white/5 text-white/30"
        }`}>
          <RefreshCw size={20} className={retryState === "retrying" ? "animate-spin" : ""} />
        </div>
        <div className="flex-1 min-w-0">
          <p className="text-[10px] font-black uppercase tracking-wider text-white/30">Retry Monitor</p>
          <div className="flex items-center gap-1.5 mt-0.5">
            {retryState === "retrying" ? (
              <span className="text-xs font-bold text-indigo-400 animate-pulse">Exponential Backoff</span>
            ) : (
              <span className="text-xs font-bold text-white/30">Idle (0 Retries)</span>
            )}
          </div>
        </div>
      </div>
    </div>
  );
}
