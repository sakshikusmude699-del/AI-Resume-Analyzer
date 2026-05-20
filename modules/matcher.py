# modules/matcher.py
# Computes resume-job description similarity using TF-IDF + Cosine Similarity

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
import numpy as np
from modules.preprocess import preprocess_text


def compute_similarity(resume_text: str, job_text: str) -> float:
    """
    Compute cosine similarity between resume and job description
    using TF-IDF vector representations.
    
    Args:
        resume_text: Raw resume text
        job_text: Raw job description text
    Returns:
        Similarity score as percentage (0-100)
    """
    # Preprocess both texts
    resume_processed = preprocess_text(resume_text)
    job_processed = preprocess_text(job_text)
    
    # Handle empty inputs
    if not resume_processed.strip() or not job_processed.strip():
        return 0.0
    
    # Build TF-IDF matrix from both documents
    vectorizer = TfidfVectorizer(
        ngram_range=(1, 2),  # Unigrams + bigrams for better matching
        max_features=5000,   # Limit vocabulary size
        min_df=1,
        sublinear_tf=True    # Apply log normalization to term frequencies
    )
    
    try:
        # Fit on both documents together, transform individually
        tfidf_matrix = vectorizer.fit_transform([resume_processed, job_processed])
        
        # Compute cosine similarity between the two vectors
        similarity = cosine_similarity(tfidf_matrix[0:1], tfidf_matrix[1:2])[0][0]
        
        # Convert to percentage
        return round(float(similarity) * 100, 2)
    
    except Exception as e:
        return 0.0


def get_common_keywords(resume_text: str, job_text: str, top_n: int = 15) -> list:
    """
    Extract the most important shared keywords between resume and job description.
    Uses TF-IDF scores to rank importance.
    
    Args:
        resume_text: Raw resume text
        job_text: Raw job description text
        top_n: Number of top keywords to return
    Returns:
        List of (keyword, score) tuples sorted by importance
    """
    resume_processed = preprocess_text(resume_text)
    job_processed = preprocess_text(job_text)
    
    if not resume_processed or not job_processed:
        return []
    
    vectorizer = TfidfVectorizer(ngram_range=(1, 1), min_df=1, max_features=2000)
    
    try:
        tfidf_matrix = vectorizer.fit_transform([resume_processed, job_processed])
        feature_names = vectorizer.get_feature_names_out()
        
        # Get TF-IDF scores for each document
        resume_scores = tfidf_matrix[0].toarray()[0]
        job_scores = tfidf_matrix[1].toarray()[0]
        
        # Find terms present in both (non-zero in both)
        common_mask = (resume_scores > 0) & (job_scores > 0)
        
        # Rank by combined importance score
        combined_scores = (resume_scores + job_scores) * common_mask
        top_indices = np.argsort(combined_scores)[::-1][:top_n]
        
        keywords = [
            (feature_names[i], round(float(combined_scores[i]), 4))
            for i in top_indices
            if combined_scores[i] > 0
        ]
        
        return keywords
    
    except Exception:
        return []


def get_unique_job_keywords(resume_text: str, job_text: str, top_n: int = 10) -> list:
    """
    Find important keywords in job description that are absent from resume.
    These represent keyword gaps to fill.
    
    Args:
        resume_text: Raw resume text
        job_text: Raw job description text
        top_n: Number of top missing keywords
    Returns:
        List of important missing keywords
    """
    resume_processed = preprocess_text(resume_text)
    job_processed = preprocess_text(job_text)
    
    if not job_processed:
        return []
    
    vectorizer = TfidfVectorizer(ngram_range=(1, 1), min_df=1, max_features=2000)
    
    try:
        tfidf_matrix = vectorizer.fit_transform([resume_processed, job_processed])
        feature_names = vectorizer.get_feature_names_out()
        
        resume_scores = tfidf_matrix[0].toarray()[0]
        job_scores = tfidf_matrix[1].toarray()[0]
        
        # Only in job description (zero in resume, non-zero in job)
        missing_mask = (resume_scores == 0) & (job_scores > 0)
        top_indices = np.argsort(job_scores * missing_mask)[::-1][:top_n]
        
        missing_keywords = [
            feature_names[i]
            for i in top_indices
            if job_scores[i] > 0 and missing_mask[i]
        ]
        
        return missing_keywords
    
    except Exception:
        return []
