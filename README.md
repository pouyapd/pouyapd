<picture>
  <source media="(prefers-reduced-motion: reduce)" srcset="assets/v2/banner-static.svg">
  <img src="assets/v2/banner.svg" width="100%" alt="Pouya Bathaei Pourmand: Applied AI / ML Engineer, RAG and LLM systems, trustworthy AI evaluation. I build RAG and LLM systems and measure where they fail, with tested, reproducible code. A map links the six projects below to a central trustworthy-AI node.">
</picture>

<p align="center">
  <a href="https://www.linkedin.com/in/pouya-bathaei-pourmand-021654325/"><img alt="LinkedIn" src="https://img.shields.io/badge/LinkedIn-Pouya%20Bathaei%20Pourmand-0a66c2?style=flat-square&logo=linkedin&logoColor=white"></a>
  <a href="mailto:pouyapd68@gmail.com"><img alt="Email" src="https://img.shields.io/badge/email-pouyapd68%40gmail.com-0a1330?style=flat-square&logo=gmail&logoColor=5ee7ff"></a>
  <a href="https://pouyapd.github.io/GroundedAI/"><img alt="GroundedAI live demo" src="https://img.shields.io/badge/live%20demo-GroundedAI-2ea043?style=flat-square"></a>
  <a href="https://doi.org/10.5281/zenodo.19513187"><img alt="Preprint DOI" src="https://img.shields.io/badge/preprint-10.5281%2Fzenodo.19513187-1d3461?style=flat-square"></a>
</p>

**Applied AI / ML Engineer · Trustworthy AI, RAG & LLM evaluation.** I build AI systems and test when their outputs can be trusted: where they fail, why they fail, and whether a change really helps on held-out data. I apply this to RAG and LLM applications, where answers should be traceable to supporting evidence, and to robot navigation, where the output of a learned model must be safe to act on. My code comes with tests, CI and stated limits.

**MSc in Computer Engineering (Artificial Intelligence curriculum), University of Genoa, July 2026.** My MSc thesis research was carried out in collaboration with **CNR-IEIIT** within the EU Horizon Europe project [REXASI-PRO](https://cordis.europa.eu/project/id/101070028). I evaluated five pretrained neural trajectory predictors for smart-wheelchair navigation, analysed where they fail, and described the failure regions as interpretable rules that could support safer decisions.

**One focus, four areas:**

- **Trustworthy AI and evaluation:** model reliability, failure analysis, held-out and pre-registered tests, statistical testing and confidence intervals.
- **RAG and LLM systems:** hybrid retrieval and reranking, citation grounding, checks of each answer statement against its sources, LoRA fine-tuning compared with the base model ([GroundedAI](https://github.com/pouyapd/GroundedAI), [TrustRAG](https://github.com/pouyapd/TrustRAG)).
- **AI engineering:** Python, FastAPI, PostgreSQL + pgvector, automated testing and CI/CD.
- **Safe autonomous systems:** black-box evaluation of neural trajectory predictors, interpretable failure rules, and reinforcement learning behind a safety filter, in offline evaluation and simulation ([SafeTraj-Experiments](https://github.com/pouyapd/SafeTraj-Experiments), [SafeNav-RL](https://github.com/pouyapd/SafeNav-RL)).

## Reliable RAG and LLM systems

Can a reader check where each answer comes from, and does the evaluation measure what it claims to measure?

### [GroundedAI](https://github.com/pouyapd/GroundedAI): evidence-grounded document question answering

<a href="https://github.com/pouyapd/GroundedAI"><picture>
  <source media="(prefers-reduced-motion: reduce)" srcset="assets/v2/cards/groundedai.png">
  <img src="assets/v2/cards/groundedai.gif" alt="Recording of the GroundedAI live demo: the optional NLI meaning check is switched on, the ferry-guide sample PDF is selected and a question is asked; the answer cites S1 and shows the quoted sentence with its page (p. 2), the lexical claim check and the meaning check; then the table of checks that ran is opened, listing retrieval, citation labels, lexical match, added details (not checked: optional rule, off by default), question relevance, meaning (entailment) and answer correctness (not assessed)" width="100%">
</picture></a>

**[▶ Try the live demo](https://pouyapd.github.io/GroundedAI/)** (runs entirely in your browser; no install) · [Repository](https://github.com/pouyapd/GroundedAI) · [Development branch](https://github.com/pouyapd/GroundedAI/tree/upgrade/evidence-quality-2026-12) · [API docs](https://groundedai-api-jyza.onrender.com/docs)

A complete document question-answering application, from PDF upload to a checked answer. Every statement comes back with the exact quoted sentence, its document and page, and the checks that ran on it; when the documents do not support an answer, it refuses and says why. It is built to help people find and inspect evidence, not to decide for them.

- **Application:** FastAPI backend, React + TypeScript frontend, SQLite FTS5 or PostgreSQL + pgvector with Alembic migrations, Docker and Docker Compose, 8 CI jobs including PostgreSQL, the Docker image and a browser check of the live demo.
- **Retrieval and verification:** page-aware chunking, hybrid retrieval (BM25 + vectors, reciprocal rank fusion), citation-label checks, a claim check of every statement against the retrieved passages, refusals with reasons, and notes when two sources or editions disagree. An optional NLI meaning check (DeBERTa-v3-xsmall, int8 ONNX) reached macro-F1 .716 on 108 hand-written test claims, against .388 for the lexical check.
- **Live version:** the real Python backend runs in the browser as WebAssembly (Pyodide), with an optional Qwen2.5-1.5B-Instruct model on the visitor's GPU (WebLLM); the API runs on Render's free tier with Neon PostgreSQL + pgvector, key-protected (it sleeps when idle, so the first request takes about a minute).
- **Development branch (December 2026, not yet merged or deployed):** a full-quality mode with three local ONNX models (bge-small embeddings, a MiniLM cross-encoder for reranking and answer-sentence scoring, RapidOCR for scanned pages), pinned by SHA-256; a Compare page that lists changes between two editions of a document with their pages; questions across a whole workspace; per-tenant API keys with document isolation; protection against cross-site writes and DNS rebinding; a script of 32 HTTP attacks, all stopped; 924 backend tests.
- **Evaluation, reported as measured:** on a held-out regulatory test written without access to the code and run once, every quote was verbatim and on the right page and 9 of 11 pre-registered thresholds were met, but answer precision (0.60, threshold 0.75) and edition-comparison noise (0.73, threshold 0.75) were not, so the branch is not released. A new held-out test is pre-registered. A LoRA fine-tune of Qwen2.5-1.5B on a free Colab T4 improved the citation format (53 of 53 replies) but lowered correctness (23 of 40 against 34), so it was not adopted ([results](https://github.com/pouyapd/GroundedAI/blob/main/docs/FINETUNING.md)).

<a href="https://github.com/pouyapd/GroundedAI/tree/upgrade/evidence-quality-2026-12"><img src="assets/v2/cards/groundedai-dev-preview.png" alt="Development preview of GroundedAI in full quality: a question about software classification asked across two editions of the public MDCG 2019-11 guidance, answered with two quoted sentences, each with its document, page 14 and an Open this page link, and a note asking the reader to check the answer" width="100%"></a>
<sub>Development preview from the local application (December 2026); not in the live demo.</sub>

### [TrustRAG](https://github.com/pouyapd/TrustRAG): evidence-level retrieval evaluation and reference construction

<a href="https://github.com/pouyapd/TrustRAG"><img src="assets/v2/cards/trustrag.png" alt="TrustRAG pipeline and evaluation layer" width="100%"></a>

Evidence-level evaluation credits a retriever only when it ranks the passage that supports the answer, judged against human evidence annotations. When several annotators marked evidence, the choice of how to combine them into one reference is part of the measurement. TrustRAG measures how much that choice matters.

- **Follow-up study (November 2026; manuscript submitted, not yet peer reviewed).** 3,475 questions from QASPER and Natural Questions. Every chunk of the gold document is ranked by up to eleven localisers (BM25, bi-encoders, ColBERT and cross-encoders) and then rescored under first-annotator, union, plurality, agreement, official and random single-annotator references.
  - Moving from the first annotator to the union raises rank-1 localisation by 4.2–9.1 points for every model.
  - Random-gold controls show that the gain is not chance or proximity alone: it is 1.7–9.3× the gain from uniform random chunks and 1.7–5.3× the gain from random chunks at the same distance.
  - A single-annotator reference compresses the differences between neural models and BM25.
  - 8–18% of a model's rank-1 "misses" are passages another annotator marked as evidence.
- **Earlier study (tag v1.1.0, September 2026):** seven localisers on 590 questions, a failure-attribution check against 200 author-labelled QASPER units (accuracy 0.700 vs 0.600), and a withdrawn BM25 result kept on record. *Language Resources and Evaluation* desk-rejected that manuscript in November 2026, without peer review.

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

[LinkedIn](https://www.linkedin.com/in/pouya-bathaei-pourmand-021654325/) · pouyapd68@gmail.com · Genoa, Italy · open to relocation

<sub>The banner's project map is a diagram of the repositories above; its motion is CSS-only, and a still version is shown when your system asks for reduced motion. The project images are figures and screenshots from those repositories, the SafeNav-RL animation replays its stored benchmark trajectories, and the GroundedAI animation is a recording of its live demo made by <a href="tools/record_groundedai_demo.py"><code>tools/record_groundedai_demo.py</code></a>. All are framed by <a href="tools/make_profile_v2_assets.py"><code>tools/make_profile_v2_assets.py</code></a>.</sub>
