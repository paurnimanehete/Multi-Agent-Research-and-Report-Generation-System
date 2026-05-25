# Changelog - Multi-Agent Academic Research & Writing Suite

All notable changes and architectural upgrades implemented to transform the system into an industry-grade **Academic Writing & Verification Suite** are documented below.

---

## [1.1.0] - 2026-05-17

### Added
- **7-Dimension Rubric Critic (`backend/app/agents/critic.py`)**:
  - Structured peer-reviewer agent evaluating draft papers against strict scholastic standards (Word Volume, Citation Density, Lit Synthesis, RQ Alignment, Evidence Grounding, Academic Tone, Completeness).
  - Enforced a quality pass threshold of $\ge 85$.
  - Generates targeted section-specific critique JSON packets to enable incremental, surgical rewrites of failed sections.
  - Limits execution revision loops to a maximum of 3 cycles to guarantee pipeline determinism.
- **Academic Citation Service (`backend/app/services/citation_service.py`)**:
  - Comprehensive citation formatter supporting **APA 7th Edition**, **IEEE Reference Standard**, and **MLA 9th Edition**.
  - Dynamic citation key generator producing short alphanumeric identifiers (e.g. `Smith2023`).
  - Regex-based parser scanning text and substituting citation tags (e.g. `[CITATION:Smith2023]`) with formatted inline citation markers.
  - Automatically compiles and appends a hanging-indented bibliography list sorted alphabetically (APA/MLA) or numerically by appearance (IEEE).
- **Publication-Ready A4 PDF Compiler (`backend/app/services/pdf_service.py`)**:
  - Rebuilt the ReportLab PDF compiler to output high-end double-column layouts on A4 paper.
  - Enforced strict margins: Left = 3.0cm, Right/Top/Bottom = 2.5cm.
  - Custom canvas rendering Roman page numbers for front-matter (Cover Sheet, Abstract) and Arabic numbers (`Page X of Y`) for body sections.
  - Implemented alternating running headers (Odd: Paper Title, Even: Section Name).
  - Shaded alternating row tables centered dynamically with captions above, and figures with captions below.
- **MS Word Export Service (`backend/app/services/docx_service.py`)**:
  - Multi-page DOCX document compiler utilizing the `python-docx` engine.
  - Replicates identical academic margins, Times New Roman 11pt typography, justified paragraphs, alternating light-gray shaded tables, and hanging-indented bibliographies.
- **Upgraded API Export Routes (`backend/app/api/routes/chat.py`)**:
  - `/download-pdf/{task_id}` and `/download-docx/{task_id}` supporting query configurations (`citation_style`, `include_appendices`, `include_agent_trace`).
- **Research Quality Evaluations Dashboard (`frontend/app/evaluations/page.tsx`)**:
  - Interactive charts utilizing the `Recharts` library.
  - Reliable domain distributions bar chart, statistical claim triangulation pie chart, section citation density heatmap, and line chart representing Critic score progression over revision iterations.
- **Sliding Configuration Drawer (`frontend/app/research/page.tsx`)**:
  - Sliding drawer providing controls for target word count (5k-10k words), citation style, report outlines, and feature toggles prior to pipeline execution.
- **Report Template Scaffold (`REPORT_TEMPLATE.md`)**:
  - Canonical Markdown blueprint showing section targets, minimum volumes, and peer-review rubric weighting.

### Improved / Refactored
- **Advanced State Model (`backend/app/graph/state.py`)**:
  - Extended shared workflow state to capture advanced properties (word counts per section, total word count, citation index mapping, contested claims split, agent traces, and configuration parameters).
- **High-Coverage Planner (`backend/app/agents/planner.py`)**:
  - Upgraded Planner to decompose queries into 5-7 distinct academic questions, suggested domain keywords, and target expected source types.
- **Maximal Marginal Relevance (MMR) & Domain Reliability Researcher (`backend/app/agents/researcher.py`)**:
  - Spawns up to 21 parallel Tavily search threads and calculates source reliability coefficients based on top-level domain types (.edu/.gov = 0.95, blogs = 0.50).
  - Integrates ChromaDB MMR search queries to capture highly diverse, non-redundant context chunks.
- **Triangulated Fact-Checker (`backend/app/agents/fact_checker.py`)**:
  - Implements strict cross-referencing ($\ge 2$ independent URLs required for claim verification).
  - Contradiction filter identifying contradictory assertions and routing them to a distinct "contested claims" bucket.
  - Statistical assertion validator.
- **Resumable Section-by-Section Writer (`backend/app/agents/writer.py`)**:
  - Renders massive articles by executing key dependent sections sequentially (to feed previous sections as prompt context) and independent sections in parallel (`asyncio.gather`).
  - Integrated full resumability by checking and loading completed sections cached in Redis on system failure.
  - Automatically compiles statistical comparison Markdown tables and ASCII diagrams.
- **API Response Schemas (`backend/app/api/routes/research.py` & `backend/app/schemas/research.py`)**:
  - Enhanced `/report/{task_id}` and `/research` endpoints to support additive configurations and advanced properties without breaking changes.
- **Client API & Hooks (`frontend/lib/api.ts` & `frontend/hooks/use-research.ts`)**:
  - Integrated optional configuration parameters into start-up payloads.
- **System Requirements (`backend/requirements.txt`)**:
  - Added explicit installations of `python-docx`, `reportlab`, and `sqlmodel` to secure environment health.
