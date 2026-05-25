"use client";

import { ArrowUp, ArrowDown, TrendingUp, TrendingDown } from "lucide-react";
import { motion } from "framer-motion";

interface MetricCardProps {
  title: string;
  value: string | number;
  unit?: string;
  change?: number;
  icon?: React.ReactNode;
}

export function MetricCard({
  title,
  value,
  unit,
  change,
  icon,
}: MetricCardProps) {
  const isPositive = change !== undefined && change >= 0;

  return (
    <motion.div
      whileHover={{ y: -5, scale: 1.02 }}
      className="p-6 glass rounded-[1.5rem] border border-white/5 hover:border-primary/30 transition-all duration-300 group"
    >
      <div className="flex items-start justify-between">
        <div className="flex-1">
          <p className="text-[10px] font-black text-white/30 uppercase tracking-[0.2em] mb-3 group-hover:text-primary transition-colors">{title}</p>
          <div className="flex items-baseline gap-1">
            <span className="text-3xl font-black text-white tracking-tighter">
              {value}
            </span>
            {unit && <span className="text-sm font-bold text-white/40">{unit}</span>}
          </div>

          {change !== undefined && (
            <div
              className={`flex items-center gap-1.5 mt-4 px-2 py-1 rounded-lg w-fit text-[10px] font-black uppercase tracking-widest ${
                isPositive ? "bg-green-500/10 text-green-400" : "bg-red-500/10 text-red-400"
              }`}
            >
              {isPositive ? (
                <TrendingUp size={12} />
              ) : (
                <TrendingDown size={12} />
              )}
              <span>{Math.abs(change)}% Δ</span>
            </div>
          )}
        </div>

        {icon && (
          <div className="w-14 h-14 rounded-2xl bg-white/5 border border-white/10 flex items-center justify-center group-hover:scale-110 transition-transform shadow-xl">
            {icon}
          </div>
        )}
      </div>
    </motion.div>
  );
}
