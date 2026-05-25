import { useState, useEffect, useCallback } from "react";
import { api } from "@/lib/api";
import { ResearchTask } from "@/lib/types";

export function useResearch() {
  const [taskId, setTaskId] = useState<string | null>(null);
  const [task, setTask] = useState<ResearchTask | null>(null);
  const [isLoading, setIsLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const submitResearch = async (
    query: string,
    target_word_count?: number,
    citation_style?: string,
    report_type?: string
  ) => {
    setIsLoading(true);
    setError(null);
    try {
      const { task_id } = await api.startResearch(query, target_word_count, citation_style, report_type);
      setTaskId(task_id);
      // Store in local storage for history
      const history = JSON.parse(localStorage.getItem("research_history") || "[]");
      localStorage.setItem("research_history", JSON.stringify([task_id, ...history]));
    } catch (err: any) {
      setError(err.message);
    } finally {
      setIsLoading(false);
    }
  };

  useEffect(() => {
    if (!taskId) return;

    let intervalId: NodeJS.Timeout;

    const pollStatus = async () => {
      try {
        const statusData = await api.getStatus(taskId);
        setTask(statusData);
        if (statusData.status === "completed" || statusData.status === "failed") {
          clearInterval(intervalId);
        }
      } catch (err: any) {
        setError(err.message);
        clearInterval(intervalId);
      }
    };

    pollStatus(); // Initial call
    intervalId = setInterval(pollStatus, 2000);

    return () => clearInterval(intervalId);
  }, [taskId]);

  return { taskId, task, submitResearch, isLoading, error };
}
