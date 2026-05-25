"use client";

import React, { useState, useEffect } from 'react';
import { motion } from 'framer-motion';
import { History, User, Bot, Clock, RotateCcw, ChevronRight } from 'lucide-react';
import { Card, CardHeader, CardTitle, CardContent } from '@/components/ui/card';
import { Button } from '@/components/ui/button';
import { format } from 'date-fns';

interface Version {
  id: string;
  version_number: int;
  created_at: string;
  author: string;
  sections: Record<string, string>;
}

interface VersionHistoryProps {
  taskId: string;
  onVersionSelect: (version: Version) => void;
}

export const VersionHistory: React.FC<VersionHistoryProps> = ({ taskId, onVersionSelect }) => {
  const [versions, setVersions] = useState<Version[]>([]);

  useEffect(() => {
    fetchVersions();
  }, [taskId]);

  const fetchVersions = async () => {
    try {
      const response = await fetch(`${process.env.NEXT_PUBLIC_API_URL}/api/v1/chat/versions/${taskId}`);
      const data = await response.json();
      setVersions(data);
    } catch (error) {
      console.error("Failed to fetch versions", error);
    }
  };

  return (
    <Card className="bg-background/50 backdrop-blur-xl border-none shadow-xl h-full">
      <CardHeader className="py-4 border-b">
        <CardTitle className="text-sm font-semibold flex items-center gap-2">
          <History className="w-4 h-4 text-primary" />
          Version History
        </CardTitle>
      </CardHeader>
      <CardContent className="p-0">
        <div className="divide-y">
          {versions.map((v, i) => (
            <motion.div
              key={v.id}
              initial={{ opacity: 0 }}
              animate={{ opacity: 1 }}
              whileHover={{ backgroundColor: "rgba(255,255,255,0.05)" }}
              className="p-4 cursor-pointer group transition-colors"
              onClick={() => onVersionSelect(v)}
            >
              <div className="flex justify-between items-center mb-1">
                <span className="text-sm font-medium text-foreground flex items-center gap-2">
                  Version {v.version_number}
                  {i === 0 && <span className="text-[10px] bg-green-500/20 text-green-500 px-1.5 py-0.5 rounded">Active</span>}
                </span>
                <span className="text-[10px] text-muted-foreground flex items-center gap-1">
                  <Clock className="w-3 h-3" />
                  {format(new Date(v.created_at), 'MMM d, HH:mm')}
                </span>
              </div>
              <div className="flex items-center gap-2 mt-2">
                <div className="w-5 h-5 rounded-full bg-primary/10 flex items-center justify-center">
                  {v.author === 'AI' ? <Bot className="w-3 h-3 text-primary" /> : <User className="w-3 h-3 text-primary" />}
                </div>
                <span className="text-[11px] text-muted-foreground">Edited by {v.author}</span>
                <ChevronRight className="w-3 h-3 ml-auto text-muted-foreground opacity-0 group-hover:opacity-100 transition-all transform group-hover:translate-x-1" />
              </div>
            </motion.div>
          ))}
          {versions.length === 0 && (
            <div className="p-8 text-center text-sm text-muted-foreground">
              No versions found.
            </div>
          )}
        </div>
      </CardContent>
    </Card>
  );
};
