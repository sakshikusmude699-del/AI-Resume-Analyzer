# modules/skill_extractor.py
# Extracts skills from text by matching against a curated skills database

import re
import pandas as pd
import os


def load_skills_db(csv_path: str = None) -> pd.DataFrame:
    """
    Load skills database from CSV file.
    
    Args:
        csv_path: Path to skills CSV. Auto-detects relative path if None.
    Returns:
        DataFrame with columns: skill, category
    """
    if csv_path is None:
        # Determine path relative to this module
        base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        csv_path = os.path.join(base_dir, 'skills.csv')
    
    try:
        df = pd.read_csv(csv_path)
        return df
    except Exception as e:
        # Return empty dataframe if file not found
        return pd.DataFrame(columns=['skill', 'category'])


def extract_skills(text: str, skills_df: pd.DataFrame = None) -> dict:
    """
    Extract skills mentioned in text by matching against the skills database.
    Uses whole-word matching to avoid false positives.
    
    Args:
        text: Resume or job description text
        skills_df: DataFrame with skills. Loaded automatically if None.
    Returns:
        Dict with:
            - found_skills: list of matched skill names
            - skill_categories: dict of {skill: category}
            - category_counts: dict of {category: count}
    """
    if skills_df is None:
        skills_df = load_skills_db()
    
    text_lower = text.lower()
    found_skills = []
    skill_categories = {}
    
    for _, row in skills_df.iterrows():
        skill = str(row['skill'])
        category = str(row['category'])
        
        # Create regex pattern for whole-word matching
        # Escape special regex characters in skill name
        pattern = r'\b' + re.escape(skill.lower()) + r'\b'
        
        if re.search(pattern, text_lower):
            found_skills.append(skill)
            skill_categories[skill] = category
    
    # Count skills per category
    category_counts = {}
    for cat in skill_categories.values():
        category_counts[cat] = category_counts.get(cat, 0) + 1
    
    return {
        "found_skills": list(set(found_skills)),  # Deduplicate
        "skill_categories": skill_categories,
        "category_counts": category_counts
    }


def get_missing_skills(resume_skills: list, job_skills: list) -> list:
    """
    Identify skills in job description not present in resume.
    Case-insensitive comparison.
    
    Args:
        resume_skills: Skills extracted from resume
        job_skills: Skills required by job description
    Returns:
        List of missing skills
    """
    resume_lower = {s.lower() for s in resume_skills}
    missing = [s for s in job_skills if s.lower() not in resume_lower]
    return missing


def get_matched_skills(resume_skills: list, job_skills: list) -> list:
    """
    Identify skills present in both resume and job description.
    
    Args:
        resume_skills: Skills extracted from resume
        job_skills: Skills required by job description
    Returns:
        List of matched skills
    """
    resume_lower = {s.lower() for s in resume_skills}
    matched = [s for s in job_skills if s.lower() in resume_lower]
    return matched


def calculate_skill_match_score(resume_skills: list, job_skills: list) -> float:
    """
    Calculate what percentage of job skills appear in the resume.
    
    Args:
        resume_skills: Skills from resume
        job_skills: Skills from job description
    Returns:
        Float between 0 and 100
    """
    if not job_skills:
        return 0.0
    
    matched = get_matched_skills(resume_skills, job_skills)
    score = (len(matched) / len(job_skills)) * 100
    return round(score, 2)
