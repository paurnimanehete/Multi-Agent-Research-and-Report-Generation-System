# Multi-Agent Research & Report Generation System — Project Overview

## What It Does
The system is a production-grade Agentic AI platform that takes a natural language research query and autonomously produces a structured Markdown report. It does this by breaking the query into sub-questions, searching the web, fact-checking findings, drafting the report, critiquing its own work for quality, and iteratively refining it—all without human intervention.

## High-Level Architecture
The system follows a client-server architecture with an asynchronous backend processing pipeline:
1. **Frontend / User:** Submits a query via a POST request to the backend API.
2. **Backend API (FastAPI):** Immediately returns a `task_id` and kicks off a background task via `asyncio`.
3. **Research Service:** Uses **LangGraph** to orchestrate a directed stateful graph of agents. It streams status updates to **Redis** (the state store) so the frontend can poll for progress.
4. **Vector Store:** Uses **ChromaDB** to embed and store retrieved documents.

## The 5-Agent Pipeline
The core of the system is a LangGraph workflow consisting of five specialised agents, all powered locally by **Ollama** (e.g., Mistral or Llama 3):

1. 🧠 **Planner Agent:** Decomposes the raw user query into 3–5 specific, researchable sub-questions.
2. 🔍 **Researcher Agent:** Performs parallel web searches (using the **Tavily API**) for the sub-questions and stores deduplicated source documents in ChromaDB using embeddings.
3. ✅ **Fact Checker Agent:** Cross-references the top 10 gathered sources to validate claims, tagging them as either verified or conflicting.
4. ✍️ **Writer Agent:** Takes the verified claims and drafts a full Markdown report with sections like Executive Summary, Key Findings, Detailed Analysis, Risks, Conclusion, and Citations.
5. 🧐 **Critic Agent:** Reviews the draft report, assigning a score (0-100) and confidence scores. It can request a rewrite (routing back to the Writer up to a hardcoded limit of 3 iterations) or sign off on the final report.

## Tech Stack
| Layer | Technology | Purpose |
|---|---|---|
| **LLM** | Ollama (Mistral / Llama3) | Local inference for all agents |
| **Orchestration** | LangGraph | Directed stateful graph with conditional loops |
| **Web Search** | Tavily API | Real-time web search for research questions |
| **Vector DB** | ChromaDB (persistent) | Stores & retrieves source documents via embeddings |
| **State Store** | Redis | Async task status, logs, and report persistence |
| **Backend API** | FastAPI + Uvicorn | Async REST API, background task execution |
| **Frontend** | Next.js 16 + React 19 | Dashboard, research UI, report viewer |
| **UI Components** | Radix UI + shadcn/ui + Tailwind | Component library |
| **Animations** | Framer Motion | UI transitions |
| **Charts** | Recharts | Data visualisation |
| **Flow Diagrams** | React Flow | Agent pipeline visualisation |
| **Containerisation** | Docker + Docker Compose | Full-stack deployment |

## Deployment & API
The system is designed to be fully asynchronous. The API provides endpoints to submit a research task (`/api/v1/research`), poll its live status (`/api/v1/status/{task_id}`), and retrieve the final report once completed (`/api/v1/report/{task_id}`). It can be deployed locally using Docker Compose, spinning up FastAPI, Redis, ChromaDB, and Ollama services.
