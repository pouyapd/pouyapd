<picture>
  <source media="(prefers-reduced-motion: reduce)" srcset="assets/v2/banner-static.svg">
  <img src="assets/v2/banner.svg" width="100%" alt="Pouya Bathaei Pourmand: Applied AI Engineer, LLMs, RAG and trustworthy AI. I build RAG and LLM systems and measure where they fail, with tested, reproducible code. A map links the six projects below to a central trustworthy-AI node.">
</picture>

<p align="center">
  <a href="https://www.linkedin.com/in/pouya-bathaei-pourmand-021654325/"><img alt="LinkedIn" height="20" src="assets/v2/badges/linkedin.svg"></a>
  <a href="mailto:pouyapd68@gmail.com"><img alt="Email" height="20" src="assets/v2/badges/email.svg"></a>
  <a href="https://pouyapd.github.io/DocStress/"><img alt="DocStress browser demo" height="20" src="assets/v2/badges/demo.svg"></a>
  <a href="https://doi.org/10.5281/zenodo.19513187"><img alt="Preprint DOI" height="20" src="assets/v2/badges/preprint.svg"></a>
</p>

**Applied AI Engineer | LLMs, RAG & Trustworthy AI.** I build AI systems and test when their outputs can be trusted: where they fail, why they fail, and whether a change really helps on held-out data. I apply this to RAG and LLM applications, where answers should be traceable to supporting evidence, and to robot navigation, where the output of a learned model must be safe to act on. My code comes with tests, CI and stated limits.

<h2 align="center">DocStress | Stress-Testing Document Question-Answering Systems</h2>

<p align="center">DocStress tests a document question answering (RAG) system by editing its documents in controlled ways.</p>

<p align="center">
<a href="https://pouyapd.github.io/DocStress/"><picture><source media="(prefers-reduced-motion: reduce)" srcset="assets/v2/showcase/docstress-showcase.png"><img src="assets/v2/showcase/docstress-showcase.gif" width="100%" alt="DocStress in 16 seconds. A question-answering system is tested on a fictional employee handbook. The documents are edited in controlled ways and 208 tests run. The built-in naive baseline passes all 9 original questions but fails 23 of 95 after the edits. One failure is opened: the rule changed to 60 days, the answer still says 30. It is traced to the answer stage, replayed, and shrunk to a minimal example."></picture></a>
</p>

<p align="center">
<a href="https://pouyapd.github.io/DocStress/"><b>Open the live demo</b></a> · <a href="https://github.com/pouyapd/DocStress">Repository</a> · <a href="https://github.com/pouyapd/pouyapd/raw/main/assets/v2/showcase/docstress-showcase.mp4">Download&nbsp;video&nbsp;(1080p&nbsp;MP4)</a>
<br>
<sub>A real run from the live app, sped up: 208 tests on fictional documents. The system that fails here is the built-in naive baseline.</sub>
</p>

<br>

---

<br>

<h2 align="center">TrustRAG | Evidence-Level Retrieval Evaluation</h2>

<p align="center">A research evaluation framework: how much do retrieval scores depend on whose evidence counts?</p>

<p align="center">
<a href="https://github.com/pouyapd/TrustRAG"><picture><source media="(prefers-reduced-motion: reduce)" srcset="assets/v2/showcase/trustrag-showcase.png"><img src="assets/v2/showcase/trustrag-showcase.gif" width="100%" alt="TrustRAG in 25 seconds. One real question and its document, cut into 16 passages. Five annotators mark two different passages, and both answer the question. Five retrieval models rank all passages. Judged by the first annotator, all five models miss at rank 1; judged by every annotator, four are right. Across 1,278 questions, hit@1 rises by 5.6 to 9.1 points for the same rankings, and the lead of MiniLM-L6 over BM25 changes from 2.2 points, not significant, to 5.0 points, significant."></picture></a>
</p>

<p align="center">
<a href="https://github.com/pouyapd/TrustRAG"><b>Repository</b></a> · <a href="https://github.com/pouyapd/TrustRAG/blob/main/studies/reference_sensitivity_2026-11/README.md">Study documentation</a> · <a href="https://github.com/pouyapd/TrustRAG#reproduce-the-results">Reproduce the results</a> · <a href="https://github.com/pouyapd/pouyapd/raw/main/assets/v2/showcase/trustrag-showcase.mp4">Download&nbsp;video&nbsp;(1080p&nbsp;MP4)</a>
<br>
<sub>One real question, chosen to show the effect, then the scores for all 1,278 questions of the Natural Questions sample. <a href="tools/render_trustrag_showcase.py">Drawn from the public results</a> of 28 November 2026. Question and quotes: Natural Questions and Wikipedia, CC BY-SA 3.0.</sub>
</p>

<br>

---

**MSc in Computer Engineering (Artificial Intelligence curriculum), University of Genoa, July 2026.** My MSc thesis research was carried out in collaboration with **CNR-IEIIT** within the EU Horizon Europe project [REXASI-PRO](https://cordis.europa.eu/project/id/101070028). I evaluated five pretrained neural trajectory predictors for smart-wheelchair navigation, analysed where they fail, and described the failure regions as interpretable rules that could support safer decisions.

**One focus, four areas:**

- **Trustworthy AI and evaluation:** model reliability, failure analysis, held-out and pre-registered tests, statistical testing and confidence intervals.
- **RAG and LLM systems:** controlled stress tests that trace each failure to its pipeline stage, hybrid retrieval and reranking, citation grounding, checks of each answer statement against its sources, LoRA fine-tuning compared with the base model ([DocStress](https://github.com/pouyapd/DocStress), [TrustRAG](https://github.com/pouyapd/TrustRAG)).
- **AI engineering:** Python, FastAPI, PostgreSQL + pgvector, automated testing and CI/CD.
- **Safe autonomous systems:** black-box evaluation of neural trajectory predictors, interpretable failure rules, and reinforcement learning behind a safety filter, in offline evaluation and simulation ([SafeTraj-Experiments](https://github.com/pouyapd/SafeTraj-Experiments), [SafeNav-RL](https://github.com/pouyapd/SafeNav-RL)).

## Reliable RAG and LLM systems

Can a reader check where each answer comes from, and does the evaluation measure what it claims to measure?

### [DocStress](https://github.com/pouyapd/DocStress) (evolved from GroundedAI): stress tests for document question answering

**[▶ Try the browser demo](https://pouyapd.github.io/DocStress/)** (runs in your browser; no install) · [Repository](https://github.com/pouyapd/DocStress) · [Results with a language model](https://github.com/pouyapd/DocStress/blob/main/docs/docstress/EXTERNAL_SYSTEMS.md) · [Benchmark](https://github.com/pouyapd/DocStress/blob/main/docs/docstress/BENCHMARK.md) · [How the suites are built](https://github.com/pouyapd/DocStress/blob/main/docs/docstress/SUITES.md)

DocStress tests a document question answering (RAG) system by editing its documents in controlled ways: a value changed, a unit restated, a page break before the value, a sentence turned into a table, an outdated edition left next to the current one, a reworded question. Every answer is checked against the value that is right by construction, so no human labels or model judges are needed. Each failure is traced to the first stage that went wrong (extraction, retrieval, answer or citation), saved as a case file that replays byte for byte, and can be shrunk to a minimal case.

DocStress evolved from GroundedAI, a document question answering application that I started in October 2026 in the same repository. GroundedAI answers from PDFs with checked quotes; since December 2026, DocStress extends that work to a wider question: where does such a system break when its documents change? GroundedAI is now frozen inside the same repository as the first reference system that DocStress tests.

- **Method:** six synthetic suites (57 facts, 676 tests per target), deterministic PDF rendering, two controls that must pass every test, and four planted bugs that must be found at their own stage (all found, no false alarms). Results carry Wilson intervals; systems are compared on the same tests with an exact McNemar test and a bootstrap over facts. A separate held-out evaluation of DocStress itself, on systems with injected defects, found all 2,875 defective outputs with no false alarm on clean systems ([details](https://github.com/pouyapd/DocStress/blob/main/docs/docstress/DIAGNOSTIC_EVALUATION.md)).
- **Software:** a Python engine with a command line, a local FastAPI app and a React + TypeScript interface (suites, systems, runs, a failure explorer with replay and shrink, analytics, reports with JSON and CSV export). The same engine runs in the browser with Pyodide. Any system can be tested over a four-endpoint HTTP protocol. CI runs more than 1,200 tests, a reproducibility check of the benchmark and end-to-end browser checks of both demos.
- **Two systems with a language model:** question answering programs from tutorials of LangChain and LlamaIndex, both with Llama 3.1 (8B), took all six suites in one run; the protocol and six predictions were published before it. Both answered 56 of 57 questions right on the documents as written. With an outdated edition next to the current one, they passed only 21 and 36 of 57 tests; in the others they gave the outdated figure, or both. When a page break cut a sentence before its figure, one of them sometimes finished it with a made-up number. The run also showed two errors of DocStress; both are corrected, and the page gives the numbers before and after ([results and all answers](https://github.com/pouyapd/DocStress/blob/main/docs/docstress/EXTERNAL_SYSTEMS.md)).
- **Two systems without one:** on the six suites, GroundedAI (its last development version) passed 58.1% of the tests and a simple BM25 baseline, written for this benchmark, 55.6%; the difference is not significant (McNemar p = 0.33; bootstrap interval of the difference −8.8 to +12.8 points). Both fail mostly at the answer stage (279 of GroundedAI's 283 failures, 187 of the baseline's 300); the baseline also fails at retrieval (78) and citation (35). With an outdated edition next to the current one, GroundedAI stated both figures in 40 of 57 tests and warned that its sources disagree in 52.
- **Where it started (GroundedAI):** a FastAPI and React application with hybrid retrieval (BM25 + vectors, reciprocal rank fusion) on SQLite FTS5 or PostgreSQL + pgvector (SQLAlchemy, Alembic migrations), packaged with Docker. Every statement comes back with its exact quote, document and page, and the checks that ran on it; without support in the documents, it refuses and says why. Kept online as a technical record: [documentation](https://github.com/pouyapd/DocStress/blob/main/docs/GROUNDEDAI.md) · [legacy demo](https://pouyapd.github.io/GroundedAI/) · [API docs](https://groundedai-api-jyza.onrender.com/docs) (Render with Neon PostgreSQL, free tiers; sleeps when idle).
- **GroundedAI's own evaluation, as measured:** on 40 answerable questions about real NIST documents, two fixes (cleaner PDF text, looser word matching) raised correct extractive answers from 24 to 29. A stricter relevance check, the released default, lowered this to 25 but refused 4 of 6 unanswerable questions instead of 1. An optional NLI meaning check reached macro-F1 0.72 on 108 hand-written test claims, against 0.41 for the default lexical check. On a held-out regulatory test run once, 9 of 11 pre-registered thresholds were met, but answer precision (0.60, threshold 0.75) and edition-comparison noise were not, so that development branch was not released. A LoRA fine-tune of Qwen2.5-1.5B improved the citation format but lowered correctness (23 of 40 against 34), so it was not adopted ([results](https://github.com/pouyapd/DocStress/blob/main/docs/FINETUNING.md)).
- **Limits:** fictional, clean, single-column English PDFs written by one author; every question asks for one figure; the tested systems are two tutorial programs with one small language model and two small systems without one. The results describe these systems on these suites, not accuracy on real documents.

### [TrustRAG](https://github.com/pouyapd/TrustRAG): evidence-level retrieval evaluation and reference construction

<a href="https://github.com/pouyapd/TrustRAG"><img src="assets/v2/cards/trustrag.png" alt="TrustRAG pipeline and evaluation layer" width="100%"></a>

Evidence-level evaluation credits a retriever only when it ranks the passage that supports the answer, judged against human evidence annotations. When several annotators marked evidence, the choice of how to combine them into one reference is part of the measurement. TrustRAG measures how much that choice matters.

- **Expanded study (November 2026; submitted to *Information Processing & Management* (IP&M), not accepted or published).** 3,475 questions from QASPER and Natural Questions. Every chunk of the gold document is ranked by up to eleven localisers (BM25, bi-encoders, ColBERT and cross-encoders) and then rescored under first-annotator, union, plurality, agreement, official and random single-annotator references.
  - The figures below are for the two main samples (2,197 and 1,278 questions), with six models on QASPER and five on Natural Questions, as released on 28 November 2026.
  - Moving from the first annotator to the union raises rank-1 localisation by 4.2–9.1 points for every model.
  - Random-gold controls show that the gain is not chance or proximity alone: it is 1.7–9.3× the gain from uniform random chunks and 1.7–5.3× the gain from random chunks at the same distance.
  - A single-annotator reference compresses the differences between neural models and BM25.
  - 8–18% of a model's rank-1 "misses" are passages another annotator marked as evidence.
- **Earlier study (tag v1.1.0, September 2026):** seven localisers on 590 questions, a failure-attribution check against 200 author-labelled QASPER units (accuracy 0.700 vs 0.600), and a withdrawn BM25 result kept on record. This study is the foundation that the expanded study builds on.

Cluster-level permutation tests with Holm correction (exact McNemar as a secondary test), cluster bootstrap intervals, power analysis, Krippendorff's α. 228 reported metric values were re-derived independently, and the analyses re-run from released text-free per-question files. All runs are CPU-only with small to mid-size models. The one human adjudication was done by me alone, with no second annotator. Software and annotation data on Zenodo: [10.5281/zenodo.22879358](https://doi.org/10.5281/zenodo.22879358), [10.5281/zenodo.22879569](https://doi.org/10.5281/zenodo.22879569).

## Safety-aware autonomous systems

The same questions for learned components in robot navigation: where do they fail, and can the system stay safe when they do? Each card links to its repository; the images are real outputs of those projects. All robot results are from offline evaluation or simulation, not from a physical robot.

<table>
<tr>
<td width="50%" valign="top">

<a href="https://github.com/pouyapd/SafeTraj-Experiments"><img src="assets/v2/cards/safetraj-experiments.png" alt="Strict success per orientation bin for five pretrained trajectory predictors" width="100%"></a>

**[SafeTraj-Experiments](https://github.com/pouyapd/SafeTraj-Experiments)** · MSc thesis

Black-box evaluation of five pretrained neural trajectory predictors for a smart wheelchair (REXASI-PRO): 200 sampled commands × 3 goals per model. Strict success ranged from **25.3 % to 99.3 %** under identical conditions; failures concentrate at initial orientations near ±π, and depth-4 decision trees turn them into explicit rules. 42 checks recompute the thesis numbers from the published files.

</td>
<td width="50%" valign="top">

<a href="https://github.com/pouyapd/SafeNav-RL"><img src="assets/v2/cards/safenav-rl.gif" alt="Animated replay of stored benchmark trajectories on the first expert test scenario: the potential field with the filter reaches the goal, both PPO agents time out, go-to-goal without the filter collides" width="100%"></a>

**[SafeNav-RL](https://github.com/pouyapd/SafeNav-RL)** · simulation

PPO navigation agents behind a discrete-time control-barrier-function speed filter. The filter removed every collision (**3,600 simulated test episodes**), but the robot deadlocks in front of obstacles, by two mechanisms that depend on training. A planning-level recovery layer, with the filter unchanged, raised expert success from 39–46 % to about **85 %**. In two layouts outside the training distribution this gain held, but success fell to 63–74 %, and a classical planner with the exact map did better. A PPO-Lagrangian baseline, in one untuned configuration, did not replace the filter. [Project page](https://pouyapd.github.io/SafeNav-RL/); manuscript not peer reviewed.

</td>
</tr>
<tr>
<td width="50%" valign="top">

<a href="https://github.com/pouyapd/SafeTraj-Prototype"><img src="assets/v2/cards/safetraj-prototype.png" alt="SafeTraj dashboard evaluating one command" width="100%"></a>

**[SafeTraj-Prototype](https://github.com/pouyapd/SafeTraj-Prototype)** · toolkit

The failure-analysis workflow as a reusable tool for any trajectory predictor: trajectory metrics and rule checks, input-novelty percentiles (reported separately from outcomes, because a typical input can still fail), risk maps and decision-tree failure rules. One implementation behind a Python library, CLI, FastAPI service and Streamlit dashboard, with 46 tests. [Hosted API](https://safetraj-api.onrender.com/docs) (version 2.0.0, Render free tier).

</td>
<td width="50%" valign="top">

<a href="https://github.com/pouyapd/trajectory-failure-analysis"><img src="assets/v2/cards/trajectory-failure-analysis.png" alt="Binned risk maps for the ETH and Hotel scenes" width="100%"></a>

**[trajectory-failure-analysis](https://github.com/pouyapd/trajectory-failure-analysis)** · preprint

The same approach on real pedestrian trajectories (ETH dataset, 719 trajectories, two scenes) for a damped constant-velocity predictor. All 16 preprint values are reproduced from pinned raw data. Additional analyses show the limits: held-out tree accuracy does not exceed a constant baseline, and part of the positional signal in one scene is consistent with a horizon effect. [Preprint](https://doi.org/10.5281/zenodo.19513187), not peer-reviewed.

</td>
</tr>
</table>

## Academic service

- **Journal reviewer, *Information Processing & Management* (Elsevier).** One peer review, recorded on 30 November 2026. [View ORCID peer-review record](https://orcid.org/0009-0000-6875-6275). The journal is in the first quartile (Q1) of each of its subject categories in SJR 2025 ([SCImago](https://www.scimagojr.com/journalsearch.php?q=12689&tip=sid)).

## Tools I use in these projects

- **LLM and retrieval:** Hugging Face Transformers · PEFT/LoRA · sentence-transformers · BM25 · cross-encoder rerankers · NLI verification · LangChain · Ollama · WebLLM · ONNX Runtime · ChromaDB · pgvector
- **ML and evaluation:** Python · PyTorch · scikit-learn · NumPy · pandas · SciPy · Gymnasium · Matplotlib
- **Backend and engineering:** FastAPI · SQLAlchemy and Alembic · PostgreSQL · SQLite · Docker · GitHub Actions · pytest · Playwright · Prometheus-format metrics · React with TypeScript · Streamlit · Git

## Other projects

- [superstore-analysis](https://github.com/pouyapd/superstore-analysis): end-to-end BI workflow with Python, SQL and Power BI.
- [AdventureWorks-SQL-Project](https://github.com/pouyapd/AdventureWorks-SQL-Project): SQL Server analysis and data-quality queries on AdventureWorks2019.

## Contact

[LinkedIn](https://www.linkedin.com/in/pouya-bathaei-pourmand-021654325/) · pouyapd68@gmail.com · open to relocation in Europe

<sub>The banner's project map is a diagram of the repositories above; its motion is CSS-only, and a still version is shown when your system asks for reduced motion. The DocStress animation is recorded from its live demo by <a href="tools/record_docstress_showcase.py"><code>tools/record_docstress_showcase.py</code></a> and edited by <a href="tools/render_docstress_showcase.py"><code>tools/render_docstress_showcase.py</code></a>; it has a still version too. The other project images are figures and screenshots from those repositories, and the SafeNav-RL animation replays its stored benchmark trajectories; they are framed by <a href="tools/make_profile_v2_assets.py"><code>tools/make_profile_v2_assets.py</code></a>.</sub>
