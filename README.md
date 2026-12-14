# PRISM
## Prerequisite-aware Retrieval for Individualized Student Mastery

PRISM is a research proof of concept exploring how prerequisite relationships and learner concept mastery can inform personalized educational explanations using Retrieval-Augmented Generation (RAG).

**Status:** Research prototype, not a production-ready educational platform.

## Research Motivation

Conventional RAG systems retrieve information primarily through semantic similarity. PRISM explores whether learner mastery and prerequisite relationships can help condition LLM-generated educational explanations.

The current implementation primarily evaluates learner-conditioned generation using fixed retrieved context. It does not establish that prerequisite-aware document retrieval improves learning outcomes.

## Core Components

- Concept-level learner mastery tracking.
- Bayesian Knowledge Tracing (BKT).
- Curriculum prerequisite knowledge graph.
- Effective mastery calculation incorporating prerequisite mastery.
- Dense vector retrieval over curriculum chunks.
- Learner-conditioned LLM answer generation.
- Adaptive explanation difficulty and content coverage.

## Student Learning Journey

The learner prototype connects the core steps of a study session:

1. **Textbook:** `/library/mathematics` opens the bundled Class 10 Mathematics chapters.
2. **PRISM Tutor:** `/learn/mathematics/quadratic-equations` supports the current Mathematics chapters 3, 4 and 7, with the matching textbook and learner-selected concept.
3. **Practice:** `/practice/mathematics` loads available curriculum topics and server-graded questions.
4. **Quiz:** the current standalone quick quiz covers Chapter 4 factorisation. Practice offers it only after a single-topic factorisation session.
5. **Mastery update:** submitted answers update the learner's concept mastery through the backend.
6. **Personalized revision:** the dashboard uses saved mastery and prerequisite relationships to show recommended next steps.

This remains a research prototype. Chapter 4 is the only standalone quiz, Science student tools are not available, and textbook coverage is not the same as tutor or practice coverage. The interface marks unavailable student tools as coming soon.

## Technology Stack

| Layer | Technology |
|---|---|
| Frontend | Astro 7, TypeScript, Tailwind CSS 4 |
| Backend | Python, FastAPI |
| Relational database | PostgreSQL |
| Knowledge graph | Neo4j 5 |
| Vector database | Qdrant |
| Embeddings | Sentence Transformers, BAAI/bge-small-en-v1.5 |
| Generation | Ollama, Qwen3:8b |

## Mastery Model

The current effective mastery calculation is:

`M_effective = M_direct * [(1-d) + d * mean(prerequisite_masteries)]`

The prerequisite discount factor is currently 0.5. The implementation uses a simplified, single-hop adjustment. Missing prerequisite mastery records are skipped. Edge strength and evidence are not incorporated.

Adaptation thresholds:
- Below 0.40: foundational explanation, high coverage.
- 0.40 to below 0.70: intermediate explanation, moderate coverage.
- 0.70 or above: advanced explanation, low coverage.

These are prototype parameters, not empirically calibrated educational thresholds.

## Research Dataset

Selected NCERT Class 10 curriculum material:

| Item | Scope |
|---|---:|
| Mathematics chapters | 3, 4, 7 |
| Science chapters | 9, 10 |
| Mathematics chunks | 68 |
| Science chunks | 124 |
| Total chunks | 192 |
| Curriculum concepts | 34 |
| Prerequisite edges | 27 |

The repository's current branch excludes the locally retained NCERT source extracts, source evidence packet, and dry-run prompt snapshots identified in `.gitignore`. Users must obtain curriculum source material independently and comply with applicable NCERT/CBSE terms.

## Experiment 3

Four generation conditions were compared using 20 benchmark questions, producing 80 generated answers:

1. Generic RAG
2. Direct mastery RAG
3. PRISM with strong prerequisite mastery
4. PRISM with weak prerequisite mastery

Retrieved context was frozen and reused across conditions. This experiment therefore investigates learner-context conditioning of generated explanations, not prerequisite-aware document retrieval.

Two AI evaluators independently rated correctness, groundedness, explanation completeness and prerequisite coverage on a five-point scale.

### Main findings

- Generic RAG achieved the highest average correctness and groundedness.
- Weak-prerequisite PRISM achieved the highest average explanation completeness and prerequisite coverage.
- Results indicate a trade-off, not uniform superiority.

Paired statistical analysis uses the 20 questions as the unit of analysis and includes Wilcoxon signed-rank tests, bootstrap confidence intervals and Holm correction.

Evaluator agreement is weaker for explanation completeness and prerequisite coverage than for correctness. The results are exploratory and require cautious interpretation.

Limitations:
- Only 20 benchmark questions.
- Synthetic learner profiles.
- Two AI evaluators, without independent human expert validation.
- No student learning outcomes measured.
- No evaluation of prerequisite-aware document retrieval.

Aggregate results are in `results/public/`.


## E2: Prerequisite-Evidence Pilot

E2 is a separate, human-rated descriptive pilot. It must not be conflated
with Experiment 3 above: the studies use different designs, conditions,
evaluation procedures and research questions.

E2 examines whether adding immediate prerequisite evidence to direct
curriculum evidence changes checklist-based answer coverage while
preserving direct-answer quality.

- **Sample:** 22 selected benchmark queries, producing 44 answers in 22
  paired A/C comparisons.
- **Condition A:** direct curriculum evidence only.
- **Condition C:** the same direct evidence plus immediate prerequisite
  evidence.
- **Selection:** the 22-query informative subset was selected from the
  40-query benchmark because condition C returned at least one prerequisite
  passage. This selection favours the combined condition by construction
  and limits generalization to the full benchmark.
- **Generation:** the same generator and controlled settings were used
  across conditions. The generator did not receive learner persona
  information.

### E2 outcomes and analysis

The primary outcomes are full-credit coverage of direct-core facts and
AS-class prerequisite facts. Per-query scores are macro-averaged across
applicable queries as the primary aggregation. Graded mean scores are
secondary; direct-optional coverage is a sensitivity analysis; RS-class
prerequisite coverage is exploratory. Pooled summaries are secondary.

The E2 results are descriptive. They do not establish causal improvement,
statistical significance, non-inferiority, student learning gains, or
persona-aware generation. The design also does not include a volume-matched
control, so any difference cannot be attributed to prerequisite content
independently of the additional context volume.

Rater agreement was substantially weaker for prerequisite checklist
categories than for direct-core facts. Prerequisite findings therefore
require particular caution.

The nine descriptive CSV outputs are stored in
`research/e2_persona_policy/results/descriptive_analysis_20261211/`.
The analysis methods and retrospective provenance limitations are
documented under `research/e2_persona_policy/evaluation/`.

The original analysis command and exact fact-score input could not be
recovered conclusively. Output checksums and derived summaries were
verified, but this does not establish the original input-to-output
linkage. See
`evaluation/ANALYSIS_PROVENANCE_RETROSPECTIVE_20261211.md`.


## Repository Structure

- `app/`: FastAPI application and research logic.
- `data/curriculum/`: Concept and prerequisite metadata.
- `frontend/`: Astro application.
- `results/public/`: Curated aggregate research results.
- `scripts/`: Data preparation and experiment scripts.
- `compose.yaml`: Local infrastructure services.
- `requirements.txt`: Python dependencies.
- `.env.example`: Environment configuration template.

Private experiment records, credentials, local source copies, and other excluded research artifacts are managed through `.gitignore`. The NCERT evidence extracts and dry-run prompt snapshots removed in this cleanup are retained locally and excluded from the current branch.

## Local Setup

Prerequisites:
- Python 3.12 recommended for a fresh environment.
- Node.js 22.12 or later.
- Docker and Docker Compose.
- Ollama with Qwen3:8b available.

Clone the repository:

    git clone https://github.com/aashi2709/Prism.git
    cd Prism

Configure environment:

    cp .env.example .env

Edit `.env` and replace placeholder passwords. Never commit `.env`.

Start infrastructure:

    docker compose up -d

This starts PostgreSQL, Neo4j and Qdrant only. It does not start the backend, frontend or Ollama.

Load the prototype curriculum concepts into PostgreSQL before registering learners:

    python scripts/load_poc_concepts_to_postgres.py

New learner registration creates an initial zero-mastery record for each loaded concept. For existing local learners created before this behavior was added, initialize any missing records with:

    python scripts/initialize_poc_mastery.py

Install Python dependencies:

    python -m venv .venv
    source .venv/bin/activate
    pip install -r requirements.txt

Start backend:

    uvicorn app.main:app --reload

API documentation: http://localhost:8000/docs

Install and start frontend:

    cd frontend
    npm ci
    npm run dev

Ensure Ollama is running and the configured model is available:

    ollama pull qwen3:8b

The RAG workflow also requires locally prepared curriculum corpus data and a populated Qdrant collection. The repository does not provide a one-command full-stack deployment.

For production deployment, configure the hosting environment to route `/api` requests to the FastAPI backend. The proxy in `frontend/astro.config.mjs` is for local development only.

## Research Reproducibility

Useful scripts:
- `scripts/run_experiment3.py`
- `scripts/resume_experiment3.py`
- `scripts/experiment3_preflight.py`
- `scripts/analyze_experiment3_statistics.py`
- `scripts/run_controlled_ablation_v2.py`

These workflows may require local corpus data, initialized databases, a populated vector collection and a running Ollama instance.

Raw experiment records and evaluator-level data are intentionally excluded. Only curated aggregate results are published.

## Limitations and Future Work

1. Prerequisite relationships currently influence learner context and generation rather than dense document retrieval.
2. Mastery propagation is simplified and uses fixed parameters.
3. The curriculum dataset is limited to selected chapters.
4. Learner profiles are synthetic.
5. AI evaluation needs independent human expert validation.
6. No controlled study with actual students has been conducted.
7. Production security, scalability and reliability have not been validated.

Future work includes prerequisite-aware retrieval and reranking, calibrated learner modelling, larger benchmarks, human evaluation and controlled student studies.

## Attribution

Curriculum metadata is based on selected NCERT/CBSE Class 10 Mathematics and Science material. NCERT textbook content remains the property of its respective rights holders. The specified NCERT source extracts, evidence packet, and dry-run prompt snapshots are excluded from the current branch. This cleanup does not rewrite earlier Git history.

---

**PRISM**
Prerequisite-aware Retrieval for Individualized Student Mastery
Research proof of concept for prerequisite-informed personalization in educational RAG systems.
