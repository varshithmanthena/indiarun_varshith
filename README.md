# Antigravity Candidate Recommendation & Ranking Engine

This repository contains the source code, metadata, and final ranking results for the Intelligent Candidate Discovery & Ranking Challenge. 

Our solution is a high-performance candidate recommendation engine tailored to identify the top 100 fits for the **Senior AI Engineer - Founding Team** role at **Redrob AI**.

---

## 1. Executive Summary & Approach

- **Proposed Solution**: A multi-stage, context-aware candidate recommendation engine that processes the candidate pool by combining hard criteria filtering, target title profiling, experience alignment, location scoring, and notice period constraints with a multiplicative behavioral-signals modifier.
- **Differentiation**: Standard systems rely on rigid keyword matching, leading to "keyword-stuffer" traps (e.g., a Graphic Designer listing "RAG" and "Pinecone"). Antigravity differentiates by checking the **authenticity** and **progression** of the candidate's career:
  1. It disqualifies candidates with irrelevant professions who stuffed their profiles with keywords.
  2. It disqualifies candidates whose entire career is in consulting/services firms (TCS, Infosys, Wipro, Accenture, Cognizant, Capgemini, etc.) unless they have prior product-company experience.
  3. It uses a multiplicative behavioral modifier based on recruiter response rates, login recency, and availability status.

---

## 2. JD Parsing & Candidate Evaluation

The engine extracts and scores the following criteria from the Job Description:
- **Must-Have Core Skills**: Embeddings-based retrieval (sentence-transformers, RAG, vector search) AND Vector databases/hybrid search (Pinecone, Weaviate, Qdrant, Milvus, FAISS, OpenSearch) AND Python AND ranking evaluation frameworks (NDCG, MAP, MRR).
- **Preferred Skills**: LLM fine-tuning (LoRA, QLoRA, PEFT).
- **Target Experience Level**: 5–9 years of experience preferred (ideal range 6–8 years total).
- **Target Locations**: Noida/Pune (100% fit), tier-1 Indian cities (Delhi NCR, Mumbai, Bangalore, Hyderabad) or willing to relocate (85%-60% fit).
- **Notice Period**: Prefer sub-30 days notice.

---

## 3. The Matching Engine: Scoring and Ranking

Candidates are evaluated through a weighted scoring matrix:
1. **Title Alignment (35%)**: Core AI/ML/NLP titles (e.g., Staff ML Engineer, Search Engineer, Recommendation Systems Engineer) receive maximum score. Standard Backend/Software roles receive partial score. Irrelevant roles (HR, marketing, designers) are disqualified.
2. **Technical Core Match (35%)**: Checks existence and proficiency level of must-have and nice-to-have skills.
3. **Experience Alignment (15%)**: Evaluates stated years of experience against the 6-8 year sweet-spot.
4. **Location Fit (10%)**: Rewards candidates residing in Pune/Noida or tier-1 Indian tech cities.
5. **Notice Period (5%)**: Scores shorter notice periods higher.

### Multipliers:
- **Consulting History Modifier**: Disqualifies candidates who have only worked at consulting/IT services firms. Applies a penalty (0.85) if currently in services but has prior product history.
- **Availability / Activity Modifier**: Evaluates response rate, last login recency, and open-to-work flag to score active availability.

---

## 4. Trust, Safety, and Quality Control

### Honeypot & Anomaly Detection
The synthetic dataset contains honeypots designed to trap keyword-matching systems. Antigravity employs a three-pronged anomaly detection filter:
1. **Technology Age Check**: Disqualifies profiles claiming experience in technologies exceeding their actual age. (e.g., claiming >3 years of experience in QLoRA or >3.6 years in LangChain/LlamaIndex as of June 2026).
2. **Career Timeline Check**: Disqualifies profiles where a job's `duration_months` exceeds the calendar time elapsed between start and end dates (e.g., claiming 10 years of experience at a job started 2 years ago).
3. **Expertise Inflation Check**: Disqualifies profiles claiming `expert` status in 5+ skills with 0 months of duration.

### Fact-Based Reasonings
For each candidate in the top 100, the system generates a factual Match Rationale. The rationale is strictly derived from the candidate's JSON profile and lists:
- Stated title and years of experience.
- Current employer (contextualizing product/scale).
- Crucial matching skills (e.g., Rag, Pinecone).
- Current location and notice period.

---

## 5. System Architecture & Complete Workflow

```
[Candidate Pool JSONL] -> [Honeypot Filter] -> [Title Filter] -> [Scoring Matrix] -> [Modifiers] -> [Sort & Tie-Break] -> [Top 100 CSV]
```

1. **Ingestion**: Candidate profiles are streamed line-by-line to run in \(O(N)\) time with a tiny memory footprint.
2. **Honeypot & Title Filtering**: Fake profiles and irrelevant roles are purged first.
3. **Evaluation**: Matches are scored on skills, YOE, location, notice period, company history, and platform activity.
4. **Sorting & Tie-Breaking**: Sorted by score descending, then candidate_id ascending for deterministic ranking.
5. **Output**: Writes exactly 100 candidates to a valid CSV.

---

## 6. How to Reproduce

### Requirements
- **Python**: Standard Python 3.8+ (no external dependencies required).

### Execution Command
To run the ranker and output the top 100 candidates:
```bash
python rank.py --candidates ../[PUB] India_runs_data_and_ai_challenge/[PUB] India_runs_data_and_ai_challenge/India_runs_data_and_ai_challenge/candidates.jsonl --out ./submission.csv
```

### Validation Command
To validate the generated CSV:
```bash
python "../[PUB] India_runs_data_and_ai_challenge/[PUB] India_runs_data_and_ai_challenge/India_runs_data_and_ai_challenge/validate_submission.py" "./submission.csv"
```
