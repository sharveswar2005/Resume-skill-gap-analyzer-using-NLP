import pdfplumber
import spacy
import re
from typing import Optional

# Load spaCy model
try:
    nlp = spacy.load("en_core_web_sm")
except OSError:
    # If not found, we'll need to handle this in the app level or main entry point
    nlp = None

def extract_text_from_pdf(file_path: str) -> str:
    """Extracts text from a PDF file using pdfplumber."""
    text = ""
    try:
        with pdfplumber.open(file_path) as pdf:
            for page in pdf.pages:
                text += page.extract_text() + "\n"
    except Exception as e:
        print(f"Error extracting PDF: {e}")
    return text

def preprocess_text(text: str) -> str:
    """
    Cleans and preprocesses text:
    - Lowercasing
    - Removal of special characters/punctuation
    - Stopword removal
    - Tokenization and Lemmatization
    """
    if not text:
        return ""
    
    # Simple regex cleaning for non-spaCy fallback or initial pass
    text = re.sub(r'\s+', ' ', text)  # Remove extra whitespace
    
    if nlp is None:
        # Fallback if spaCy is not loaded
        return text.lower()

    doc = nlp(text.lower())
    
    # Filter out stopwords, punctuation and non-alphabetic tokens
    # Keep lemmatized tokens
    clean_tokens = [
        token.lemma_ for token in doc 
        if not token.is_stop and not token.is_punct and not token.is_space
    ]
    
    return " ".join(clean_tokens)

def get_raw_text(file) -> Optional[str]:
    """Helper to get text from uploaded file object (Streamlit) or path."""
    if hasattr(file, "name"):
        if file.name.endswith('.pdf'):
            with pdfplumber.open(file) as pdf:
                return "\n".join(page.extract_text() for page in pdf.pages if page.extract_text())
        elif file.name.endswith('.txt'):
            return file.read().decode("utf-8")
    return None
