"use client";

import { motion } from "framer-motion";
import { CheckCircle2, Circle, Loader2, Brain, Search, ShieldCheck, PenTool, Cpu } from "lucide-react";

const steps = [
  { id: "planner", name: "Planner", logs_pattern: "Planner", icon: Brain },
  { id: "researcher", name: "Researcher", logs_pattern: "Researcher", icon: Search },
  { id: "fact_checker", name: "Fact Checker", logs_pattern: "Fact Checker", icon: ShieldCheck },
  { id: "writer", name: "Writer", logs_pattern: "Writer", icon: PenTool },
  { id: "critic", name: "Critic", logs_pattern: "Critic", icon: Cpu },
];

export function PipelineStatus({ logs }: { logs: string[] }) {
  const currentStepIndex = steps.reduce((acc, step, index) => {
    if (logs.some(log => log.includes(step.logs_pattern))) {
      return index;
    }
    return acc;
  }, 0);

  return (
    <div className="w-full py-12 px-4 md:px-12 relative">
      {/* Connection Lines Background */}
      <div className="absolute top-1/2 left-0 w-full h-[1px] bg-white/5 -translate-y-1/2 z-0 md:px-24" />
      
      <div className="flex items-center justify-between relative z-10">
        {steps.map((step, index) => {
          const isCompleted = index < currentStepIndex;
          const isActive = index === currentStepIndex;
          const Icon = step.icon;
          
          return (
            <div key={step.id} className="flex flex-col items-center relative">
              {/* Node */}
              <motion.div
                initial={false}
                animate={isActive ? { 
                  scale: [1, 1.1, 1],
                  boxShadow: ["0 0 0px rgba(99,102,241,0)", "0 0 20px rgba(99,102,241,0.4)", "0 0 0px rgba(99,102,241,0)"]
                } : {}}
                transition={isActive ? { repeat: Infinity, duration: 3 } : {}}
                className={`w-14 h-14 md:w-20 md:h-20 rounded-3xl flex flex-col items-center justify-center transition-all duration-500 border-2 ${
                  isCompleted ? "bg-green-500/10 border-green-500 text-green-500" :
                  isActive ? "bg-primary/20 border-primary text-primary" :
                  "bg-white/5 border-white/10 text-white/20"
                }`}
              >
                {isActive ? (
                  <div className="relative">
                    <Icon size={28} className="md:size-32" />
                    <div className="absolute -top-1 -right-1 w-3 h-3 bg-primary rounded-full animate-ping" />
                  </div>
                ) : isCompleted ? (
                  <CheckCircle2 size={28} className="md:size-32" />
                ) : (
                  <Icon size={28} className="md:size-32" />
                )}
              </motion.div>

              {/* Label */}
              <div className="absolute -bottom-10 left-1/2 -translate-x-1/2 text-center w-32">
                <span className={`text-[10px] md:text-xs font-black uppercase tracking-[0.2em] transition-colors duration-500 ${
                  isActive ? "text-primary" : isCompleted ? "text-green-500" : "text-white/20"
                }`}>
                  {step.name}
                </span>
                {isActive && (
                  <motion.p 
                    initial={{ opacity: 0 }}
                    animate={{ opacity: 1 }}
                    className="text-[8px] text-primary/60 font-bold uppercase tracking-widest mt-1 animate-pulse"
                  >
                    Processing...
                  </motion.p>
                )}
              </div>

              {/* Active Connection Line (from previous to current) */}
              {index > 0 && index <= currentStepIndex && (
                <div className="absolute top-1/2 right-full w-full h-[2px] bg-gradient-to-r from-green-500 to-primary -translate-y-1/2 -z-10 pointer-events-none" 
                     style={{ width: 'calc(100% * 1.5)' }} 
                />
              )}
            </div>
          );
        })}
      </div>
    </div>
  );
}
