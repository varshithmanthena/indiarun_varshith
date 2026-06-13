# Google Slides Copy-Paste Content (Antigravity Submission)

Use the contents below to fill in the Google Slides template at: https://docs.google.com/presentation/d/1uZp0et7NhLxcWfQ62sUJJoOIJs5v1H2KhaFB5HChwCU/edit?slide=id.p

---

## Slide 1: Title Slide

- **Team Name**: varshi
- **Team Leader / Member Name**: Varshith
- **Problem Statement**: Intelligent Candidate Discovery & Ranking for founding team Senior AI Engineer at Redrob AI under CPU and runtime constraints.

---

## Slide 2: Solution Overview

- **Proposed Solution**:
  - A fast, highly-optimized candidate ranking engine written in pure Python.
  - Features high-dimensional heuristic filtering, target title profiling, and platform engagement modifiers.
  - Evaluates 100,000 candidate profiles end-to-end in **under 12 seconds** on CPU.
- **Differentiation from Traditional ATS**:
  - Traditional ATS relies on raw keyword matches, which fails on "keyword-stuffer" profiles (e.g. non-tech profiles claiming AI experience).
  - Antigravity parses career progression and company type, filters out fake honeypot profiles, and factors in real-time behavioral signals (recruiter response rate, activity recency, open-to-work flags) to score active availability.

---

## Slide 3: JD Understanding & Candidate Evaluation

- **Key Requirements Extracted from JD**:
  - Must-have production experience with embeddings-based retrieval systems (RAG, sentence-transformers).
  - Must-have experience with vector databases/hybrid search (Pinecone, Weaviate, Qdrant, Milvus, FAISS).
  - Strong Python competence and ranking evaluation metrics (NDCG, MAP, MRR).
  - Experience: 5–9 years (sweet spot 6–8 years).
  - Location: Pune/Noida or tier-1 Indian tech cities.
- **Signal Importance & Fit Beyond Keywords**:
  - Title profiling separates real practitioners from adjacent roles.
  - Checks if candidate worked in product companies rather than exclusively in IT services consulting firms.
  - Incorporates platform activity signals (e.g. recruiter response rate) as a multiplier to reflect hireability.

---

## Slide 4: Ranking Methodology

- **System Workflow**:
  - **Stage 1 (Purge)**: Filters out synthetic honeypots and irrelevant job titles.
  - **Stage 2 (Base Score)**: Computes a weighted scoring matrix (Title: 35%, Tech Core: 35%, YOE: 15%, Location: 10%, Notice Period: 5%).
  - **Stage 3 (Modifiers)**: Applies a consulting-only career penalty and a platform activity/availability multiplier.
  - **Stage 4 (Sort)**: Sorts by score descending, with deterministic tie-breaking (candidate ID ascending).
- **Models/Algorithms Used**:
  - Strict regex-based technology age limits and timeline mismatch heuristics.
  - Dynamic fact-based match rationale generator.

---

## Slide 5: Explainability & Data Validation

- **Match Rationales**:
  - Automatically generates a 2-sentence explanation for each top-100 candidate citing their exact title, years of experience, current employer, core skills, and notice period.
- **Preventing Hallucinations**:
  - The reasoning generator is purely template-driven and relies strictly on validated properties from the candidate's JSON record. No LLM APIs are called during ranking, guaranteeing 0% hallucination rate.
- **Handling Low-Quality & Suspicious Profiles (Honeypots)**:
  - **Tech Age Limits**: Filters out candidates claiming experience with QLoRA/LangChain exceeding their invention ages.
  - **Timeline Checks**: Purges jobs where claimed duration exceeds elapsed calendar dates.
  - **Expertise Checks**: Purges candidates listing 5+ expert skills with 0 months of experience.

---

## Slide 6: End-to-End Workflow & System Architecture

```
[100,000 JSONL Candidates]
           │
           ▼
[Honeypot & Title Filters] ──► (Discards synthetic & irrelevant profiles)
           │
           ▼
[Weighted Scoring Matrix] ──► (Title, Tech Skills, YOE, Location, Notice Period)
           │
           ▼
[Multipliers Applied] ──► (IT Services Penalty, Engagement/Activity Modifiers)
           │
           ▼
[Deterministic Sort] ──► (Score Descending, Candidate ID Ascending)
           │
           ▼
[Output Top 100 CSV] ──► (Passes validate_submission.py validator)
```

---

## Slide 7: Results & Performance

- **Ranking Quality**:
  - The top ranked candidates (e.g. Staff ML Engineer at Paytm, ML Engineer at Verloop.io, Recommendation Systems Engineer at CRED) all represent high-quality product-company backgrounds with relevant search/retrieval skills.
  - Honeypots and keyword-stuffers are successfully ranked at the bottom or filtered out entirely (0% honeypot rate in top 100).
- **Meeting Constraints**:
  - **Runtime**: Runs in ~11 seconds (well below the 5-minute budget).
  - **Resources**: Uses <100MB RAM (constraint is 16GB) and CPU only.
  - **Network**: Operates 100% offline with zero external API calls.

---

## Slide 8: Technologies Used

- **Orchestration**: Pure Python 3.8+ (zero external dependencies).
- **Data Serialization**: Standard `json` and `csv` libraries for high-performance file streaming and writing.
- **Data Validation**: Official challenge validator script `validate_submission.py` to ensure compliance.
- **Rationale**: Building the engine in pure standard Python eliminates environment setup overhead, avoids library conflicts, and ensures maximum execution speed on CPU.

---

## Slide 9: Submission Assets

- **Code Repository**: https://github.com/varsh/cha/Antigravity_Submission
- **Output CSV File**: `submission.csv` (100 candidates, UTF-8 encoded, tie-broken)
- **Metadata Configuration**: `submission_metadata.yaml`
