"use client";

import Link from "next/link";
import { usePathname } from "next/navigation";
import {
  BarChart3,
  Beaker,
  BookOpen,
  LayoutGrid,
  LogOut,
  Settings,
  TrendingUp,
  X,
  Sparkles
} from "lucide-react";
import { Button } from "@/components/ui/button";
import { motion } from "framer-motion";

interface SidebarProps {
  open?: boolean;
  onClose?: () => void;
}

export function Sidebar({ open = true, onClose }: SidebarProps) {
  const pathname = usePathname();

  const menuItems = [
    { icon: LayoutGrid, label: "Dashboard", href: "/dashboard" },
    { icon: Beaker, label: "Research", href: "/research" },
    { icon: TrendingUp, label: "Agents", href: "/agents" },
    { icon: BookOpen, label: "Reports", href: "/reports" },
    { icon: BarChart3, label: "Evaluations", href: "/evaluations" },
    { icon: Settings, label: "Settings", href: "/settings" },
  ];

  return (
    <>
      {/* Mobile overlay */}
      {open && (
        <div
          className="fixed inset-0 bg-black/80 backdrop-blur-sm z-40 lg:hidden"
          onClick={onClose}
        />
      )}

      {/* Sidebar */}
      <aside
        className={`fixed left-0 top-0 h-screen bg-[#050505] border-r border-white/5 transition-all duration-300 z-50 lg:relative lg:translate-x-0 ${
          open ? "translate-x-0 w-72" : "-translate-x-full w-72"
        } flex flex-col`}
      >
        {/* Header */}
        <div className="p-8">
          <div className="flex items-center justify-between mb-2">
            <div className="flex items-center gap-3">
              <div className="w-10 h-10 rounded-xl bg-gradient-to-br from-primary to-accent flex items-center justify-center shadow-lg shadow-primary/20">
                <Sparkles size={20} className="text-white" />
              </div>
              <span className="font-black text-xl tracking-tighter text-white">RESEARCH<span className="text-primary">AI</span></span>
            </div>
            <button
              onClick={onClose}
              className="lg:hidden p-2 hover:bg-white/5 rounded-xl transition text-white/50"
            >
              <X size={20} />
            </button>
          </div>
          <p className="text-[10px] uppercase tracking-[0.3em] font-bold text-white/20 ml-1">Autonomous Swarm</p>
        </div>

        {/* Navigation */}
        <nav className="flex-1 overflow-y-auto px-4 py-4 space-y-1">
          {menuItems.map((item) => {
            const isActive = pathname === item.href;
            return (
              <Link
                key={item.href}
                href={item.href}
                className={`relative flex items-center gap-4 px-4 py-4 rounded-xl transition-all duration-300 group ${
                  isActive 
                    ? "bg-primary/10 text-white" 
                    : "text-white/40 hover:text-white hover:bg-white/5"
                }`}
              >
                {isActive && (
                  <motion.div 
                    layoutId="active-nav"
                    className="absolute left-0 w-1 h-6 bg-primary rounded-r-full"
                  />
                )}
                <item.icon className={`w-5 h-5 transition-colors ${isActive ? "text-primary" : "group-hover:text-primary"}`} />
                <span className="font-semibold text-sm tracking-tight">{item.label}</span>
              </Link>
            );
          })}
        </nav>

        {/* Footer */}
        <div className="p-6 mt-auto">
          <div className="glass p-4 rounded-2xl border border-white/5 bg-white/[0.02]">
            <div className="flex items-center gap-3 mb-4">
              <div className="w-10 h-10 rounded-full bg-gradient-to-tr from-primary/40 to-accent/40 border border-white/10" />
              <div className="flex-1 min-w-0">
                <p className="text-sm font-bold truncate text-white">Researcher User</p>
                <p className="text-[10px] text-white/30 truncate">Premium Plan</p>
              </div>
            </div>
            <Button
              variant="ghost"
              className="w-full justify-start gap-3 text-xs font-bold text-red-400 hover:text-red-300 hover:bg-red-500/10 rounded-xl px-4"
            >
              <LogOut size={16} />
              Termiante Session
            </Button>
          </div>
        </div>
      </aside>
    </>
  );
}
