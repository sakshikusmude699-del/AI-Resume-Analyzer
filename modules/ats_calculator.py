# modules/ats_calculator.py
# Computes weighted ATS compatibility score based on multiple resume factors

import re


def check_education_presence(text: str) -> bool:
    """
    Detect if education section is present in resume text.
    Looks for keywords like university, degree, bachelor, etc.
    """
    education_keywords = [
        'education', 'university', 'college', 'bachelor', 'master',
        'phd', 'degree', 'b.tech', 'm.tech', 'b.e', 'm.e', 'mba',
        'graduate', 'undergraduate', 'diploma', 'b.sc', 'm.sc', 'gpa',
        'cgpa', 'honours', 'honors'
    ]
    text_lower = text.lower()
    return any(kw in text_lower for kw in education_keywords)


def check_experience_presence(text: str) -> bool:
    """
    Detect if work experience section is present.
    """
    experience_keywords = [
        'experience', 'work history', 'employment', 'internship', 'intern',
        'engineer', 'developer', 'analyst', 'manager', 'consultant',
        'worked', 'company', 'organization', 'position', 'role', 'responsibilities'
    ]
    text_lower = text.lower()
    return any(kw in text_lower for kw in experience_keywords)


def check_projects_presence(text: str) -> bool:
    """
    Detect if a projects section is present.
    """
    project_keywords = [
        'project', 'projects', 'built', 'developed', 'created', 'implemented',
        'portfolio', 'github', 'deployed', 'application', 'system', 'platform'
    ]
    text_lower = text.lower()
    return any(kw in text_lower for kw in project_keywords)


def calculate_keyword_density(resume_text: str, job_text: str) -> float:
    """
    Calculate how many job description keywords appear in the resume.
    Keyword density = overlapping meaningful words / total job words
    
    Args:
        resume_text: Raw resume text
        job_text: Raw job description text
    Returns:
        Float 0-100 representing keyword match percentage
    """
    # Extract words (3+ chars, alpha only)
    def get_words(text):
        return set(re.findall(r'\b[a-zA-Z]{3,}\b', text.lower()))
    
    resume_words = get_words(resume_text)
    job_words = get_words(job_text)
    
    if not job_words:
        return 0.0
    
    common = resume_words.intersection(job_words)
    density = (len(common) / len(job_words)) * 100
    return min(round(density, 2), 100.0)


def calculate_ats_score(
    skill_match_score: float,
    keyword_density: float,
    has_education: bool,
    has_experience: bool,
    has_projects: bool
) -> dict:
    """
    Calculate final weighted ATS score using the formula:
    
    ATS Score = (skill_score * 0.40) + (keyword_score * 0.20) +
                (experience * 0.20) + (project * 0.10) + (education * 0.10)
    
    Args:
        skill_match_score: Percentage of job skills found in resume (0-100)
        keyword_density: Keyword overlap percentage (0-100)
        has_education: Boolean - education section detected
        has_experience: Boolean - experience section detected
        has_projects: Boolean - projects section detected
    Returns:
        Dictionary with overall score and component breakdown
    """
    # Convert booleans to percentage scores (present = 100, absent = 0)
    education_score = 100.0 if has_education else 0.0
    experience_score = 100.0 if has_experience else 0.0
    project_score = 100.0 if has_projects else 0.0
    
    # Apply weights
    weighted_skills = skill_match_score * 0.40
    weighted_keywords = keyword_density * 0.20
    weighted_experience = experience_score * 0.20
    weighted_projects = project_score * 0.10
    weighted_education = education_score * 0.10
    
    # Final score (capped at 100)
    total_score = min(
        weighted_skills + weighted_keywords + weighted_experience +
        weighted_projects + weighted_education,
        100.0
    )
    
    return {
        "ats_score": round(total_score, 1),
        "components": {
            "Skills Match (40%)": round(weighted_skills, 1),
            "Keyword Density (20%)": round(weighted_keywords, 1),
            "Experience (20%)": round(weighted_experience, 1),
            "Projects (10%)": round(weighted_projects, 1),
            "Education (10%)": round(weighted_education, 1),
        },
        "raw_scores": {
            "skill_match": round(skill_match_score, 1),
            "keyword_density": round(keyword_density, 1),
            "has_education": has_education,
            "has_experience": has_experience,
            "has_projects": has_projects,
        }
    }


def get_ats_rating(score: float) -> tuple:
    """
    Convert numeric ATS score to a color rating label.
    
    Args:
        score: ATS score 0-100
    Returns:
        Tuple of (label, color)
    """
    if score >= 70:
        return ("Excellent", "#00C853")
    elif score >= 40:
        return ("Average", "#FFB300")
    else:
        return ("Poor", "#D50000")
