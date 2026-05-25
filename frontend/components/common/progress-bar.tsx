"use client";

import { motion } from "framer-motion";

interface ProgressBarProps {
  value: number;
  max?: number;
  className?: string;
  showLabel?: boolean;
}

export function ProgressBar({
  value,
  max = 100,
  className = "",
  showLabel = true,
}: ProgressBarProps) {
  const percentage = (value / max) * 100;

  return (
    <div className={className}>
      <div className="w-full bg-white/10 rounded-full h-2 overflow-hidden border border-white/5">
        <motion.div
          initial={{ width: 0 }}
          animate={{ width: `${percentage}%` }}
          transition={{ duration: 0.5, ease: "easeOut" }}
          className="h-full bg-gradient-to-r from-accent to-primary rounded-full"
        />
      </div>
      {showLabel && (
        <p className="text-xs text-muted-foreground mt-1">{percentage}% Complete</p>
      )}
    </div>
  );
}
