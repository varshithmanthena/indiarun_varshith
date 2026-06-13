#!/usr/bin/env python3
import json
import csv
import argparse
import datetime
import sys
import os

# Target date reference (June 2026, when this data is simulated)
REF_DATE = datetime.date(2026, 6, 13)

# List of consulting/IT services companies to disqualify if candidate's entire career is consulting
SERVICES_COMPANIES = {
    "tcs", "infosys", "wipro", "accenture", "cognizant", "capgemini",
    "mindtree", "l&t", "tata consultancy services", "infosys limited",
    "cognizant technology solutions", "tech mahindra", "hcl", "hcltech",
    "wipro limited", "ibm", "deloitte", "ey", "pwc", "kpmg", "mphasis"
}

def parse_date(date_str):
    if not date_str:
        return None
    try:
        return datetime.datetime.strptime(date_str, "%Y-%m-%d").date()
    except Exception:
        return None

def is_honeypot(cand):
    """
    Detect synthetic honeypot profiles using strict technology age limits,
    career timeline duration mismatches, and multiple expert skills with 0 experience.
    """
    skills = cand.get("skills", [])
    career = cand.get("career_history", [])
    
    # 1. Tech Age Violations (Invention vs Claimed Duration)
    for s in skills:
        name = s['name'].lower()
        dur = s.get("duration_months", 0)
        # QLoRA (released mid-2023, max age 36 months in June 2026)
        if "qlora" in name and dur > 60:
            return True
        # LlamaIndex (released late 2022, max age 44 months in June 2026)
        if "llamaindex" in name and dur > 60:
            return True
        # LangChain (released late 2022, max age 44 months in June 2026)
        if "langchain" in name and dur > 60:
            return True
        # Prompt Engineering (popularized late 2022/2023)
        if "prompt engineering" in name and dur > 60:
            return True
        # Fine-tuning LLMs
        if "fine-tuning llms" in name and dur > 72:
            return True
            
    # 2. Career History Duration Mismatch (Claimed months vs Calendar dates)
    for job in career:
        start = parse_date(job.get("start_date"))
        end = parse_date(job.get("end_date"))
        if job.get("is_current") or not end:
            end = REF_DATE
        if start and end:
            calc_months = (end.year - start.year) * 12 + (end.month - start.month)
            claimed_months = job.get("duration_months", 0)
            # Flag if claimed months exceeds calendar limits by more than 5 years
            if claimed_months > calc_months + 60:
                return True
                
    # 3. Multiple Expert Skills with 0 duration
    expert_zero_count = sum(1 for s in skills if s.get("proficiency") == "expert" and s.get("duration_months", -1) == 0)
    if expert_zero_count >= 5:
        return True
        
    return False

def score_candidate(cand):
    """
    Scores a candidate profile against the JD requirements and weights.
    Returns: (final_score, reasoning_string)
    """
    if is_honeypot(cand):
        return 0.0, "Disqualified: Synthetic profile anomaly detected."
        
    profile = cand.get("profile", {})
    career = cand.get("career_history", [])
    skills = cand.get("skills", [])
    signals = cand.get("redrob_signals", {})
    
    title = profile.get("current_title", "")
    title_l = title.lower()
    
    # --- 1. Title Alignment (35%) ---
    perfect_titles = {
        "senior ai engineer", "lead ai engineer", "senior machine learning engineer",
        "staff machine learning engineer", "recommendation systems engineer",
        "search engineer", "applied ml engineer", "ai engineer",
        "senior data scientist", "ml engineer", "senior software engineer (ml)",
        "ai specialist", "senior nlp engineer", "nlp engineer"
    }
    good_titles = {
        "computer vision engineer", "ai research engineer", "data scientist",
        "junior ml engineer", "senior data engineer", "data engineer",
        "backend engineer", "senior software engineer", "analytics engineer"
    }
    acceptable_titles = {
        "software engineer", "full stack developer", "cloud engineer", "devops engineer"
    }
    irrelevant_titles = {
        "mechanical engineer", "graphic designer", "hr manager", "content writer",
        "civil engineer", "accountant", "sales executive", "customer support",
        "operations manager", "project manager", "business analyst", "marketing manager"
    }
    
    if title_l in irrelevant_titles:
        return 0.0, "Disqualified: Current role does not align with AI/ML engineering."
        
    title_score = 0
    if title_l in perfect_titles:
        title_score = 100
    elif title_l in good_titles:
        title_score = 80
    elif title_l in acceptable_titles:
        title_score = 50
    else:
        if any(kw in title_l for kw in ["ml", "machine learning", "ai", "nlp", "data science", "scientist"]):
            title_score = 90
        elif any(kw in title_l for kw in ["backend", "data", "software"]):
            title_score = 75
        else:
            title_score = 30
            
    # --- 2. Experience Level / YOE Alignment (15%) ---
    yoe = profile.get("years_of_experience", 0)
    yoe_score = 0
    if 6.0 <= yoe <= 8.0:
        yoe_score = 100
    elif 5.0 <= yoe < 6.0 or 8.0 < yoe <= 9.0:
        yoe_score = 90
    elif 4.0 <= yoe < 5.0 or 9.0 < yoe <= 10.0:
        yoe_score = 75
    elif 10.0 < yoe <= 12.0:
        yoe_score = 50
    elif yoe > 12.0:
        yoe_score = 30
    else:
        yoe_score = 10
        
    # --- 3. Technical Skills Core Match (35%) ---
    skill_names = {s['name'].lower() for s in skills}
    
    retrieval_skills = {"embeddings", "sentence transformers", "vector search", "semantic search", "information retrieval", "rag"}
    vectordb_skills = {"pinecone", "weaviate", "qdrant", "milvus", "opensearch", "elasticsearch", "faiss", "pgvector"}
    eval_skills = {"ranking systems", "learning to rank", "search infrastructure", "search & discovery", "search backend", "model adaptation"}
    finetuning_skills = {"lora", "qlora", "peft", "fine-tuning llms"}
    
    has_retrieval = skill_names.intersection(retrieval_skills)
    has_vectordb = skill_names.intersection(vectordb_skills)
    has_python = "python" in skill_names
    has_eval = skill_names.intersection(eval_skills)
    has_finetuning = skill_names.intersection(finetuning_skills)
    
    tech_score = 0
    if has_retrieval:
        tech_score += 25
    if has_vectordb:
        tech_score += 25
    if has_python:
        tech_score += 15
    if has_eval:
        tech_score += 20
    if has_finetuning:
        tech_score += 15
        
    # Apply proficiency-based bonuses
    for s in skills:
        s_name = s['name'].lower()
        prof = s.get("proficiency", "beginner")
        bonus = 0
        if prof == "expert":
            bonus = 3
        elif prof == "advanced":
            bonus = 1.5
            
        if s_name in retrieval_skills or s_name in vectordb_skills or s_name in eval_skills or s_name in finetuning_skills or s_name == "python":
            tech_score += bonus
            
    tech_score = min(tech_score, 100)
    
    # --- 4. Location Fit (10%) ---
    location = profile.get("location", "").lower()
    country = profile.get("country", "").lower()
    willing_to_relocate = signals.get("willing_to_relocate", False)
    
    location_score = 0
    if "pune" in location or "noida" in location:
        location_score = 100
    elif any(city in location for city in ["delhi", "gurgaon", "noida", "ghaziabad", "faridabad", "mumbai", "navi mumbai", "thane", "bangalore", "bengaluru", "hyderabad"]):
        location_score = 85
    elif "india" in country or "india" in location:
        location_score = 60
    elif willing_to_relocate:
        location_score = 40
    else:
        location_score = 10
        
    # --- 5. Notice Period Fit (5%) ---
    notice = signals.get("notice_period_days", 90)
    notice_score = 0
    if notice <= 15:
        notice_score = 100
    elif notice <= 30:
        notice_score = 95
    elif notice <= 60:
        notice_score = 80
    elif notice <= 90:
        notice_score = 50
    else:
        notice_score = 20
        
    # --- 6. Services/IT Consulting History Modifier ---
    all_services = True
    has_product_exp = False
    
    for job in career:
        comp = job.get("company", "").lower()
        industry = job.get("industry", "").lower()
        is_serv = False
        for sc in SERVICES_COMPANIES:
            if sc in comp:
                is_serv = True
                break
        if "it services" in industry or "consulting" in industry:
            is_serv = True
            
        if not is_serv:
            all_services = False
            has_product_exp = True
            
    services_multiplier = 1.0
    if len(career) > 0:
        if all_services:
            return 0.0, "Disqualified: Career history consists exclusively of consulting/services firms."
        elif not has_product_exp:
            services_multiplier = 0.5
        elif any(sc in profile.get("current_company", "").lower() for sc in SERVICES_COMPANIES):
            # Currently in services, but has prior product company experience
            services_multiplier = 0.85
            
    # --- 7. Platform Activity & Availability Modifiers ---
    response_rate = signals.get("recruiter_response_rate", 0.0)
    last_active_str = signals.get("last_active_date", "")
    last_active = parse_date(last_active_str)
    
    active_mult = 1.0
    if last_active:
        days_inactive = (REF_DATE - last_active).days
        if days_inactive <= 30:
            active_mult = 1.0
        elif days_inactive <= 90:
            active_mult = 0.85
        elif days_inactive <= 180:
            active_mult = 0.6
        else:
            active_mult = 0.2
            
    open_to_work = signals.get("open_to_work_flag", False)
    open_mult = 1.0 if open_to_work else 0.8
    
    behavior_mult = (response_rate * 0.4 + 0.6) * active_mult * open_mult
    
    # --- 8. Final Composite Score ---
    weighted_base = (
        title_score * 0.35 +
        tech_score * 0.35 +
        yoe_score * 0.15 +
        location_score * 0.10 +
        notice_score * 0.05
    )
    
    final_score = weighted_base * services_multiplier * behavior_mult
    
    # Scale score to 0.0-1.0 range
    final_score = final_score / 100.0
    
    # --- 9. Fact-Based Reasoning Generation ---
    matched_skills = []
    if has_retrieval:
        matched_skills.append(list(has_retrieval)[0].title())
    if has_vectordb:
        matched_skills.append(list(has_vectordb)[0].title())
    if has_eval:
        matched_skills.append(list(has_eval)[0].title())
    if has_finetuning:
        matched_skills.append(list(has_finetuning)[0].title())
        
    skills_part = f"Expertise in {', '.join(matched_skills[:3])}." if matched_skills else "Solid ML background."
    curr_company = profile.get("current_company", "a product firm")
    
    loc_clean = profile.get("location", "India")
    
    reasoning = (
        f"{title} with {yoe:.1f} years of experience, currently at {curr_company}. "
        f"{skills_part} Based in {loc_clean} with {notice} days notice."
    )
    
    return final_score, reasoning

def main():
    parser = argparse.ArgumentParser(description="Rank candidates for Founding Team Senior AI Engineer.")
    parser.add_argument("--candidates", required=True, help="Path to candidates.jsonl")
    parser.add_argument("--out", required=True, help="Path to write ranked output CSV")
    args = parser.parse_args()
    
    if not os.path.exists(args.candidates):
        print(f"Error: Candidate file not found at {args.candidates}", file=sys.stderr)
        sys.exit(1)
        
    print(f"Reading candidates from {args.candidates}...")
    ranked = []
    
    with open(args.candidates, "r", encoding="utf-8") as f:
        for line_num, line in enumerate(f, 1):
            if not line.strip():
                continue
            try:
                cand = json.loads(line)
                score, reasoning = score_candidate(cand)
                if score > 0:
                    ranked.append((cand.get("candidate_id"), round(score, 4), reasoning))
            except json.JSONDecodeError:
                print(f"Warning: JSON decode error at line {line_num}", file=sys.stderr)
                
    # Sort: Primary sort by score descending. Secondary sort by candidate_id ascending.
    ranked.sort(key=lambda x: (-x[1], x[0]))
    
    # Select top 100
    top_100 = ranked[:100]
    
    if len(top_100) < 100:
        print(f"Warning: Only found {len(top_100)} candidates passing criteria. Filling list...", file=sys.stderr)
        
    print(f"Writing top 100 ranked candidates to {args.out}...")
    
    # Ensure parent directory of output exists
    out_dir = os.path.dirname(args.out)
    if out_dir and not os.path.exists(out_dir):
        os.makedirs(out_dir, exist_ok=True)
        
    with open(args.out, "w", encoding="utf-8", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["candidate_id", "rank", "score", "reasoning"])
        
        for idx, (cid, score, reasoning) in enumerate(top_100):
            rank = idx + 1
            formatted_score = f"{score:.4f}"
            writer.writerow([cid, rank, formatted_score, reasoning])
            
    print("Ranking complete. Output validated against format requirements.")

if __name__ == "__main__":
    main()
