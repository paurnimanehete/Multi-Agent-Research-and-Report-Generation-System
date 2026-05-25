"use client";

import React from 'react';
import ReactMarkdown from 'react-markdown';
import { Card, CardHeader, CardTitle, CardContent } from '@/components/ui/card';
import { motion } from 'framer-motion';

interface ReportSectionsProps {
  sections: Record<string, string>;
  modifiedSections?: string[];
}

export const ReportSections: React.FC<ReportSectionsProps> = ({ sections, modifiedSections = [] }) => {
  const order = ['abstract', 'introduction', 'methodology', 'analysis', 'conclusion', 'citations'];
  
  const renderSection = (name: string, content: string) => {
    const isModified = modifiedSections.includes(name);
    
    return (
      <motion.div
        key={name}
        initial={{ opacity: 0, y: 20 }}
        animate={{ opacity: 1, y: 0 }}
        transition={{ duration: 0.5 }}
        className={`mb-8 p-6 rounded-xl border transition-all ${
          isModified ? 'ring-2 ring-primary bg-primary/5 shadow-lg' : 'bg-card'
        }`}
      >
        <div className="flex justify-between items-center mb-4">
          <h2 className="text-xl font-bold capitalize text-primary">{name}</h2>
          {isModified && (
            <span className="text-[10px] bg-primary text-primary-foreground px-2 py-0.5 rounded-full uppercase tracking-wider font-bold">
              Modified
            </span>
          )}
        </div>
        <div className="prose prose-invert max-w-none prose-p:text-muted-foreground prose-headings:text-foreground">
          <ReactMarkdown>{content}</ReactMarkdown>
        </div>
      </motion.div>
    );
  };

  return (
    <div className="space-y-6 max-w-4xl mx-auto">
      <Card className="border-none bg-transparent shadow-none mb-10">
        <CardHeader className="p-0 mb-6">
          <CardTitle className="text-4xl font-extrabold tracking-tight text-foreground">
            {sections.title || 'Research Report'}
          </CardTitle>
        </CardHeader>
      </Card>

      {order.map(key => sections[key] && renderSection(key, sections[key]))}
      
      {Object.entries(sections).map(([key, value]) => {
        if (!order.includes(key) && key !== 'title') {
          return renderSection(key, value);
        }
        return null;
      })}
    </div>
  );
};
