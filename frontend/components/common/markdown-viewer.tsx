"use client";

import { useMemo } from "react";

export function MarkdownViewer({ content }: { content: string }) {
  const renderedContent = useMemo(() => {
    if (!content) return null;

    // Very basic markdown parser for demonstration
    // In a production app, use react-markdown + remark-gfm
    return content.split("\n").map((line, i) => {
      if (line.startsWith("# ")) {
        return <h1 key={i} className="text-3xl font-bold mt-6 mb-4">{line.slice(2)}</h1>;
      }
      if (line.startsWith("## ")) {
        return <h2 key={i} className="text-2xl font-bold mt-5 mb-3">{line.slice(3)}</h2>;
      }
      if (line.startsWith("### ")) {
        return <h3 key={i} className="text-xl font-bold mt-4 mb-2">{line.slice(4)}</h3>;
      }
      if (line.startsWith("- ") || line.startsWith("* ")) {
        return <li key={i} className="ml-6 mb-1 list-disc">{line.slice(2)}</li>;
      }
      if (line.trim() === "") {
        return <div key={i} className="h-4" />;
      }
      
      // Basic bold and italic
      let processed = line
        .replace(/\*\*(.*?)\*\*/g, '<strong>$1</strong>')
        .replace(/\*(.*?)\*/g, '<em>$1</em>');

      return (
        <p 
          key={i} 
          className="mb-4 leading-relaxed text-white/80"
          dangerouslySetInnerHTML={{ __html: processed }}
        />
      );
    });
  }, [content]);

  return (
    <div className="prose prose-invert max-w-none">
      {renderedContent}
    </div>
  );
}
