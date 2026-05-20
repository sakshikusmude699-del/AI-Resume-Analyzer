# modules/preprocess.py
# Text cleaning, tokenization, and normalization pipeline

import re
import string
import nltk
from nltk.corpus import stopwords
from nltk.tokenize import word_tokenize
from nltk.stem import WordNetLemmatizer

# Download NLTK data quietly on first use
def download_nltk_data():
    """Download required NLTK corpora silently."""
    packages = ['stopwords', 'punkt', 'wordnet', 'averaged_perceptron_tagger', 'punkt_tab']
    for pkg in packages:
        try:
            nltk.download(pkg, quiet=True)
        except Exception:
            pass

download_nltk_data()

# Initialize lemmatizer
lemmatizer = WordNetLemmatizer()

# Build stop words set (English)
try:
    STOPWORDS = set(stopwords.words('english'))
except Exception:
    STOPWORDS = set()

# Additional domain-specific stop words to remove
EXTRA_STOPWORDS = {
    'etc', 'eg', 'ie', 'also', 'may', 'would', 'could', 'should',
    'use', 'used', 'using', 'work', 'worked', 'working', 'years',
    'year', 'month', 'months', 'day', 'days', 'time', 'able', 'good'
}

STOPWORDS.update(EXTRA_STOPWORDS)


def clean_text(text: str) -> str:
    """
    Full text cleaning pipeline:
    1. Lowercase
    2. Remove URLs
    3. Remove email addresses
    4. Remove special characters / punctuation
    5. Remove extra whitespace
    
    Args:
        text: Raw input text
    Returns:
        Cleaned text string
    """
    if not text:
        return ""
    
    # Step 1: Lowercase
    text = text.lower()
    
    # Step 2: Remove URLs
    text = re.sub(r'https?://\S+|www\.\S+', ' ', text)
    
    # Step 3: Remove email addresses
    text = re.sub(r'\S+@\S+', ' ', text)
    
    # Step 4: Remove numbers (optional: keep if needed for year detection)
    # text = re.sub(r'\b\d+\b', ' ', text)
    
    # Step 5: Remove punctuation except hyphens (important for tech stacks like "sci-kit")
    text = re.sub(r'[^\w\s\-]', ' ', text)
    
    # Step 6: Replace hyphens with space
    text = text.replace('-', ' ')
    
    # Step 7: Remove extra whitespace
    text = re.sub(r'\s+', ' ', text).strip()
    
    return text


def tokenize_and_filter(text: str) -> list:
    """
    Tokenize text and remove stopwords.
    Falls back to simple split if NLTK punkt not available.
    
    Args:
        text: Cleaned text string
    Returns:
        List of filtered tokens
    """
    try:
        tokens = word_tokenize(text)
    except Exception:
        tokens = text.split()
    
    # Filter: remove stopwords and very short tokens
    filtered = [
        token for token in tokens
        if token not in STOPWORDS and len(token) > 2 and token.isalpha()
    ]
    
    return filtered


def lemmatize_tokens(tokens: list) -> list:
    """
    Lemmatize tokens to their root form.
    e.g., 'designing' -> 'design', 'engineered' -> 'engineer'
    Falls back to returning tokens unchanged if NLTK data unavailable.
    
    Args:
        tokens: List of word tokens
    Returns:
        List of lemmatized tokens
    """
    try:
        return [lemmatizer.lemmatize(token) for token in tokens]
    except Exception:
        # Graceful fallback if wordnet not available
        return tokens


def preprocess_text(text: str) -> str:
    """
    Full preprocessing pipeline: clean → tokenize → filter → lemmatize → rejoin.
    Returns a cleaned single-string representation for TF-IDF vectorization.
    
    Args:
        text: Raw text input
    Returns:
        Preprocessed text string
    """
    cleaned = clean_text(text)
    tokens = tokenize_and_filter(cleaned)
    lemmatized = lemmatize_tokens(tokens)
    return ' '.join(lemmatized)


def get_word_frequency(text: str, top_n: int = 20) -> dict:
    """
    Compute word frequency distribution from text.
    
    Args:
        text: Raw or cleaned text
        top_n: Number of top words to return
    Returns:
        Dict of {word: count} sorted by frequency
    """
    cleaned = clean_text(text)
    tokens = tokenize_and_filter(cleaned)
    
    freq = {}
    for token in tokens:
        freq[token] = freq.get(token, 0) + 1
    
    # Sort by frequency descending and return top N
    sorted_freq = dict(sorted(freq.items(), key=lambda x: x[1], reverse=True)[:top_n])
    return sorted_freq
