"use client";

import { Bell, Menu, Search, Command } from "lucide-react";
import { Button } from "@/components/ui/button";

interface NavbarProps {
  onMenuClick?: () => void;
}

export function Navbar({ onMenuClick }: NavbarProps) {
  return (
    <nav className="sticky top-0 z-40 bg-transparent backdrop-blur-sm border-b border-white/5">
      <div className="flex items-center justify-between px-6 md:px-12 py-5">
        {/* Left side */}
        <div className="flex items-center gap-6 flex-1">
          <button
            onClick={onMenuClick}
            className="lg:hidden p-2 hover:bg-white/5 rounded-xl transition text-white/50"
          >
            <Menu size={24} />
          </button>
          
          <div className="hidden lg:flex items-center gap-3 bg-white/5 border border-white/10 rounded-2xl px-4 py-2 w-full max-w-md group focus-within:border-primary/50 transition-all">
            <Search size={18} className="text-white/20 group-focus-within:text-primary transition-colors" />
            <input
              placeholder="Command search..."
              className="bg-transparent border-none text-sm text-white placeholder:text-white/20 outline-none w-full"
            />
            <div className="flex items-center gap-1 px-2 py-0.5 rounded-md bg-white/5 border border-white/10 text-[10px] text-white/30 font-bold">
              <Command size={10} /> K
            </div>
          </div>
        </div>

        {/* Right side */}
        <div className="flex items-center gap-3 md:gap-6">
          <button className="p-2.5 hover:bg-white/5 rounded-2xl transition relative group border border-white/5">
            <Bell size={20} className="text-white/40 group-hover:text-white transition-colors" />
            <span className="absolute top-2.5 right-2.5 w-1.5 h-1.5 bg-primary rounded-full shadow-[0_0_10px_rgba(99,102,241,0.5)]" />
          </button>

          <div className="h-8 w-px bg-white/5 hidden md:block" />

          {/* User Profile */}
          <div className="flex items-center gap-4 group cursor-pointer">
            <div className="hidden sm:block text-right">
              <div className="text-sm font-bold text-white group-hover:text-primary transition-colors">Senior Researcher</div>
              <div className="flex items-center justify-end gap-1.5">
                <span className="w-1.5 h-1.5 rounded-full bg-green-500 animate-pulse" />
                <span className="text-[10px] uppercase tracking-widest font-black text-white/20">System Live</span>
              </div>
            </div>
            <div className="relative">
              <div className="w-10 h-10 rounded-2xl bg-gradient-to-tr from-primary to-accent p-[1px]">
                <div className="w-full h-full rounded-[15px] bg-[#050505] flex items-center justify-center text-sm font-black text-white">
                  SR
                </div>
              </div>
              <div className="absolute -bottom-1 -right-1 w-4 h-4 rounded-full bg-[#050505] border border-white/10 flex items-center justify-center">
                <div className="w-2 h-2 rounded-full bg-green-500" />
              </div>
            </div>
          </div>
        </div>
      </div>
    </nav>
  );
}
