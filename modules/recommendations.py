# modules/recommendations.py
# Generates personalized resume improvement recommendations based on analysis results

def generate_recommendations(
    ats_score: float,
    skill_match: float,
    match_percentage: float,
    missing_skills: list,
    has_education: bool,
    has_experience: bool,
    has_projects: bool,
    has_summary: bool,
    missing_keywords: list,
    raw_text: str
) -> list:
    """
    Generate a prioritized list of actionable recommendations.
    
    Args:
        ats_score: Overall ATS score (0-100)
        skill_match: Skill match percentage (0-100)
        match_percentage: Cosine similarity match %
        missing_skills: List of skills found in JD but missing from resume
        has_education: Education section detected
        has_experience: Experience section detected
        has_projects: Projects section detected
        has_summary: Summary/objective section detected
        missing_keywords: Important JD keywords missing from resume
        raw_text: Raw resume text for additional checks
    Returns:
        List of recommendation dicts: {title, description, priority, icon}
    """
    recommendations = []
    
    # --- Critical recommendations (Priority 1) ---
    
    if skill_match < 40:
        recommendations.append({
            "title": "Add Missing Technical Skills",
            "description": f"Your resume is missing {len(missing_skills)} key skills from the job description. "
                          "Add relevant skills you possess to significantly boost your ATS score.",
            "priority": "Critical",
            "icon": "🔴"
        })
    
    if not has_experience:
        recommendations.append({
            "title": "Include Work Experience Section",
            "description": "No work experience section detected. Add internships, part-time roles, "
                          "or freelance work with clear job titles and date ranges.",
            "priority": "Critical",
            "icon": "🔴"
        })
    
    if ats_score < 40:
        recommendations.append({
            "title": "Complete ATS Overhaul Needed",
            "description": "Your ATS score is critically low. Focus on adding relevant keywords from "
                          "the job description throughout your resume naturally.",
            "priority": "Critical",
            "icon": "🔴"
        })
    
    # --- High priority recommendations ---
    
    if not has_summary:
        recommendations.append({
            "title": "Add a Professional Summary",
            "description": "A concise 3-4 sentence summary at the top grabs recruiter attention and "
                          "helps ATS systems categorize your resume correctly.",
            "priority": "High",
            "icon": "🟡"
        })
    
    if not has_projects:
        recommendations.append({
            "title": "Add a Projects Section",
            "description": "Include 2-3 relevant projects with tech stack, your role, and quantifiable "
                          "outcomes. This demonstrates hands-on experience.",
            "priority": "High",
            "icon": "🟡"
        })
    
    if match_percentage < 50:
        recommendations.append({
            "title": "Improve Keyword Alignment",
            "description": "Your resume content overlaps only minimally with the job description. "
                          "Mirror the language and terminology used in the JD where applicable.",
            "priority": "High",
            "icon": "🟡"
        })
    
    if missing_skills and len(missing_skills) > 3:
        top_missing = ', '.join(missing_skills[:5])
        recommendations.append({
            "title": "Target Missing Skills",
            "description": f"Top missing skills: {top_missing}. If you have experience with these, "
                          "add them explicitly. Consider online certifications for gaps.",
            "priority": "High",
            "icon": "🟡"
        })
    
    # --- Medium priority recommendations ---
    
    if missing_keywords:
        kw_sample = ', '.join(missing_keywords[:4])
        recommendations.append({
            "title": "Add Missing Keywords",
            "description": f"Important job description keywords not found in your resume: {kw_sample}. "
                          "Weave these naturally into your experience bullets.",
            "priority": "Medium",
            "icon": "🔵"
        })
    
    # Check for quantified achievements
    import re
    has_numbers = bool(re.search(r'\d+%|\d+x|\$\d+|\d+ (users|customers|clients|projects|team)', raw_text, re.IGNORECASE))
    if not has_numbers:
        recommendations.append({
            "title": "Quantify Your Achievements",
            "description": "Add measurable results to your bullets: 'Improved performance by 40%', "
                          "'Managed team of 5', 'Reduced costs by $10K'. Numbers stand out.",
            "priority": "Medium",
            "icon": "🔵"
        })
    
    if not has_education:
        recommendations.append({
            "title": "Add Education Details",
            "description": "Include your degree, institution, and graduation year. "
                          "Even if experienced, many ATS systems filter by education.",
            "priority": "Medium",
            "icon": "🔵"
        })
    
    # Check resume length (too short or too long)
    word_count = len(raw_text.split())
    if word_count < 200:
        recommendations.append({
            "title": "Expand Your Resume Content",
            "description": "Your resume appears very brief. Aim for 400-700 words for a 1-page resume "
                          "with detailed bullet points for each role.",
            "priority": "Medium",
            "icon": "🔵"
        })
    elif word_count > 1200:
        recommendations.append({
            "title": "Trim Resume Length",
            "description": "Your resume may be too long. Aim for 1-2 pages. Remove older or irrelevant "
                          "experience to keep ATS parsing accurate.",
            "priority": "Medium",
            "icon": "🔵"
        })
    
    # --- Low priority / best practices ---
    
    recommendations.append({
        "title": "Use ATS-Friendly Formatting",
        "description": "Avoid tables, columns, headers/footers, and graphics. Use standard section "
                      "headings (Experience, Education, Skills) that ATS parsers recognize.",
        "priority": "Low",
        "icon": "🟢"
    })
    
    recommendations.append({
        "title": "Use Action Verbs",
        "description": "Start each bullet point with strong action verbs: Developed, Implemented, "
                      "Designed, Optimized, Led, Built, Automated, Reduced, Increased.",
        "priority": "Low",
        "icon": "🟢"
    })
    
    if ats_score >= 70:
        recommendations.append({
            "title": "Strong Profile — Fine-Tune Further",
            "description": "Great ATS score! Personalize each resume for specific roles by adjusting "
                          "the skill emphasis and summary to match each unique job posting.",
            "priority": "Low",
            "icon": "🟢"
        })
    
    # Sort by priority: Critical > High > Medium > Low
    priority_order = {"Critical": 0, "High": 1, "Medium": 2, "Low": 3}
    recommendations.sort(key=lambda x: priority_order.get(x["priority"], 4))
    
    return recommendations


def generate_resume_summary(
    name: str,
    found_skills: list,
    has_experience: bool,
    has_education: bool,
    match_percentage: float,
    ats_score: float
) -> str:
    """
    Generate a professional AI summary of the resume content.
    
    Args:
        name: Candidate name (or 'The candidate')
        found_skills: List of extracted skills
        has_experience: Whether experience was found
        has_education: Whether education was found
        match_percentage: Resume-job match percentage
        ats_score: Overall ATS score
    Returns:
        Summary paragraph string
    """
    # Format candidate name
    candidate = name if name != "Not detected" else "The candidate"
    
    # Skill summary (show top 5 skills)
    top_skills = ', '.join(found_skills[:5]) if found_skills else "general professional skills"
    
    # Experience context
    exp_text = "with relevant work experience" if has_experience else "seeking their next opportunity"
    
    # Education context
    edu_text = "a solid educational background" if has_education else "practical hands-on knowledge"
    
    # Match context
    if match_percentage >= 70:
        match_text = "strongly aligned with the target role"
    elif match_percentage >= 40:
        match_text = "moderately aligned with the job requirements"
    else:
        match_text = "with room to better tailor content to the target role"
    
    summary = (
        f"{candidate} presents {edu_text} and demonstrates proficiency in {top_skills}. "
        f"The resume shows {exp_text} and is {match_text}. "
        f"With an ATS compatibility score of {ats_score}/100, this profile "
        f"{'is well-positioned for automated screening.' if ats_score >= 70 else 'may benefit from keyword optimization before submission.'}"
    )
    
    return summary
