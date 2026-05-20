# modules/pdf_reader.py
# Handles PDF text extraction using pdfplumber with PyPDF2 as fallback

import pdfplumber
import PyPDF2
import re
import io


def extract_text_from_pdf(uploaded_file) -> str:
    """
    Extract raw text from an uploaded PDF file.
    Tries pdfplumber first (better accuracy), falls back to PyPDF2.
    
    Args:
        uploaded_file: Streamlit UploadedFile object
    Returns:
        Extracted text as a string
    """
    text = ""
    
    # Read file bytes
    file_bytes = uploaded_file.read()
    
    # --- Attempt 1: pdfplumber (preferred) ---
    try:
        with pdfplumber.open(io.BytesIO(file_bytes)) as pdf:
            for page in pdf.pages:
                page_text = page.extract_text()
                if page_text:
                    text += page_text + "\n"
        if text.strip():
            return text
    except Exception as e:
        pass  # Fall through to PyPDF2

    # --- Attempt 2: PyPDF2 fallback ---
    try:
        reader = PyPDF2.PdfReader(io.BytesIO(file_bytes))
        for page in reader.pages:
            page_text = page.extract_text()
            if page_text:
                text += page_text + "\n"
    except Exception as e:
        text = ""

    return text


def extract_contact_info(text: str) -> dict:
    """
    Extract name, email, phone, and LinkedIn from resume text using regex patterns.
    
    Args:
        text: Raw resume text
    Returns:
        Dictionary with contact fields
    """
    info = {
        "name": "Not detected",
        "email": "Not detected",
        "phone": "Not detected",
        "linkedin": "Not detected"
    }

    # Extract email using standard pattern
    email_pattern = r'[a-zA-Z0-9._%+\-]+@[a-zA-Z0-9.\-]+\.[a-zA-Z]{2,}'
    emails = re.findall(email_pattern, text)
    if emails:
        info["email"] = emails[0]

    # Extract phone number (various formats)
    phone_pattern = r'(\+?\d[\d\s\-\(\)]{7,15}\d)'
    phones = re.findall(phone_pattern, text)
    if phones:
        info["phone"] = phones[0].strip()

    # Extract LinkedIn URL
    linkedin_pattern = r'(linkedin\.com/in/[a-zA-Z0-9\-_%]+)'
    linkedin = re.findall(linkedin_pattern, text, re.IGNORECASE)
    if linkedin:
        info["linkedin"] = "https://" + linkedin[0]

    # Attempt to extract name from first non-empty line
    lines = [line.strip() for line in text.split('\n') if line.strip()]
    if lines:
        first_line = lines[0]
        # Name is likely short, has no digits, and no special chars
        if len(first_line) < 50 and not re.search(r'[\d@]', first_line):
            info["name"] = first_line

    return info


def detect_sections(text: str) -> dict:
    """
    Detect presence of key resume sections.
    
    Args:
        text: Raw resume text
    Returns:
        Dictionary of section: bool detected
    """
    text_lower = text.lower()
    
    sections = {
        "education": bool(re.search(r'\b(education|degree|bachelor|master|phd|university|college|b\.tech|m\.tech|b\.e|m\.e)\b', text_lower)),
        "experience": bool(re.search(r'\b(experience|work history|employment|internship|intern|job|position|role)\b', text_lower)),
        "skills": bool(re.search(r'\b(skills|technical skills|competencies|expertise|proficiency)\b', text_lower)),
        "projects": bool(re.search(r'\b(projects|portfolio|personal projects|academic projects|side projects)\b', text_lower)),
        "certifications": bool(re.search(r'\b(certification|certified|certificate|credential|license)\b', text_lower)),
        "summary": bool(re.search(r'\b(summary|objective|profile|about me|overview|introduction)\b', text_lower)),
    }
    
    return sections
