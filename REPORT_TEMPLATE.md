# Canonical Academic Report Outline Template

This document defines the rigorous structural, volumetric, and citation requirements for generating high-coverage, journal-grade research papers. 

## VOLUMETRIC AND STRUCTURAL SCHEMA

| Section Name | Key | Target Word Count | Peer-Review Grading Criteria | Expected Key Features |
| :--- | :--- | :--- | :--- | :--- |
| **Title** | `title` | 10 - 25 | Academic, professional, includes thematic keywords. | No leading hashes, formal colon-split subtitles. |
| **Abstract** | `abstract` | 300 - 450 | Volumetrically complete, includes 4-6 italicized keywords. | Background, objective, methods, key findings, implications. |
| **Introduction** | `introduction` | 800 - 1200 | Sets narrative arc, defines global problem landscape. | Historical context, significance, gap statement. |
| **Literature Review** | `literature_review` | 1200 - 1800 | Synthetic (not summarizing), lists synthetic contrasts. | Compare prior works, highlight consensus vs debates. |
| **Research Questions** | `research_questions` | 200 - 300 | Explicit, numbering required (e.g. RQ1, RQ2). | Formulated questions with domain keywords. |
| **Methodology** | `methodology` | 700 - 1000 | Deep technical rigor, step-by-step math or flow processes. | Data sources, MMR vector scoring formula, triangulation flow. |
| **Results** | `results` | 1000 - 1500 | Dense statistical results, includes comparison tables. | Shaded Markdown tables, mathematical claims, parameter stats. |
| **Discussion** | `discussion` | 900 - 1300 | Directly synthesizes RQs, refers back to Literature Review. | Critical debate answers, real-world industry implications. |
| **Limitations** | `limitations` | 400 - 600 | Transparent assessment of search limits and bias. | Tavily API free constraints, domain score gaps. |
| **Future Directions** | `future_research` | 400 - 600 | Actionable path, proposes 2-3 specific project ideas. | Algorithmic enhancements, parallel search expansions. |
| **Conclusion** | `conclusion` | 500 - 700 | Final high-level summary, key takeaway without new info. | Major contributions, global lessons learned. |
| **Acknowledgements** | `acknowledgements` | 100 - 200 | Academic credit to the orchestrating agents. | Agent roles acknowledged (Planner, Fact-Checker, Critic). |
| **References** | `references` | Varies | Properly compiled bibliography (APA 7th, IEEE, MLA). | Alphabetized or numeric hanging-indented bibliography. |
| **Appendices** | `appendices` | Varies | Contains raw search query logs and full agent decision trace. | Appendix A: Search logs; Appendix C: JSON decision trace. |

---

## STRICT ACADEMIC CRITERIA & PEER-REVIEW RUBRIC

To successfully pass the **7-Dimension Rubric Critic (Score >= 85/100)**:

1. **Word Count Compliance (Weight: 20%)**: Every section must equal or exceed its defined minimum word count.
2. **Citation Density (Weight: 15%)**: A minimum of one inline citation marker (e.g. `[CITATION:Key]`) per 150 words of body text is strictly required.
3. **Literature Synthesis (Weight: 15%)**: Literature reviews must synthesize research thematically. Sequential list-summaries of articles will fail.
4. **RQ Alignment (Weight: 15%)**: Every research question listed under `research_questions` must be explicitly answered in `discussion`.
5. **Evidence Grounding (Weight: 15%)**: At least 80% of all factual and quantitative assertions must have accompanying inline citation tags.
6. **Academic Tone (Weight: 10%)**: Strictly formal, third-person only. First-person references (`I`, `we`, `our`) and colloquialisms are completely prohibited. Appropriate hedging (e.g. *suggests*, *potentially indicates*, *preliminary results imply*) must be utilized.
7. **Structural Completeness (Weight: 10%)**: All sections in the schema must be populated with substantive content. Empty, stubbed, or missing sections will trigger immediate rewrite loops.
