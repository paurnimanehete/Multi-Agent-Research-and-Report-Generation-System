# Multi-Agent Research & Report Generation System

A production-grade Agentic AI system that uses multiple specialized agents to perform deep research and generate comprehensive reports.

## Features
- **Multi-Agent Orchestration**: Built with LangGraph for complex, stateful workflows.
- **Specialized Agents**:
  - **Planner**: Outlines research strategy.
  - **Researcher**: Searches the web via Tavily and stores context in ChromaDB.
  - **Fact Checker**: Validates claims for consistency.
  - **Writer**: Drafts high-quality Markdown reports.
  - **Critic**: Reviews and refines reports based on factual grounding.
- **Scalable Backend**: FastAPI with async execution and Redis-based status tracking.
- **Local LLM Support**: Optimized for Ollama (Mistral/Llama3).
- **Vector Search**: ChromaDB integration for persistent source retrieval.

## Prerequisites
- Python 3.11+
- Docker & Docker Compose
- Tavily API Key ([Get it here](https://tavily.com/))
- Ollama installed and running

## Getting Started

### 1. Setup Environment
Clone the repository and create a `.env` file from the example:
```bash
cp .env.example .env
# Edit .env and add your TAVILY_API_KEY
```

### 2. Run with Docker
```bash
docker-compose up --build
```

### 3. Run Locally (Development)
```bash
cd backend
python -m venv venv
source venv/bin/activate # or venv\Scripts\activate on Windows
pip install -r requirements.txt
uvicorn app.main:app --reload
```

## API Usage

### Submit Research Task
```bash
curl -X POST http://localhost:8000/api/v1/research \
     -H "Content-Type: application/json" \
     -d '{"query": "Future of Quantum Computing in 2025"}'
```

### Check Status
```bash
curl http://localhost:8000/api/v1/status/{task_id}
```

### Get Final Report
```bash
curl http://localhost:8000/api/v1/report/{task_id}
```

## Architecture
The system follows a directed acyclic graph (with loops) orchestrated by LangGraph:
1. `Planner` -> `Researcher`
2. `Researcher` -> `Fact Checker`
3. `Fact Checker` -> `Writer`
4. `Writer` -> `Critic`
5. `Critic` -> `Writer` (if rewrite required) or `END`
