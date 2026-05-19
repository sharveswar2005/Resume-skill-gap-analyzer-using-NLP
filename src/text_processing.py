import pdfplumber
import spacy
import re
from typing import Optional

# Load spaCy model for NLP preprocessing
try:
    # en_core_web_sm is a lightweight English pipeline trained on written web text.
    # We use it for tokenization, lemmatization, and stop-word removal.
    nlp = spacy.load("en_core_web_sm")
except OSError:
    nlp = None
    print("Warning: spaCy model 'en_core_web_sm' not found. Fallback preprocessing will be used.")

def extract_text_from_pdf(file_path: str) -> str:
    """
    Extracts raw text from a PDF file.
    
    Why pdfplumber? 
    It is highly reliable for extracting text from structured PDFs like resumes,
    compared to other libraries like PyPDF2 which may jumble text layouts.
    """
    text = ""
    try:
        with pdfplumber.open(file_path) as pdf:
            for page in pdf.pages:
                extracted = page.extract_text()
                if extracted:
                    text += extracted + "\n"
    except Exception as e:
        print(f"Error extracting PDF: {e}")
    return text

def preprocess_text(text: str) -> str:
    """
    Cleans and preprocesses the raw text for NLP tasks.
    
    Steps:
    1. Lowercasing: Ensures uniform case matching (e.g., 'Python' == 'python').
    2. Tokenization: Splits text into words.
    3. Lemmatization: Converts words to their base form (e.g., 'running' -> 'run').
    4. Stopword Removal: Removes common words ('the', 'is') that don't add semantic value.
    """
    if not text:
        return ""
    
    # Basic cleaning: remove extra whitespace and special characters
    text = re.sub(r'\s+', ' ', text)
    
    if nlp is None:
        # Fallback if spaCy is missing
        return text.lower().strip()

    # Process text through the spaCy pipeline
    doc = nlp(text.lower())
    
    # Filter tokens: remove stopwords, punctuation, and spaces, then keep the lemma (base word)
    clean_tokens = [
        token.lemma_ for token in doc 
        if not token.is_stop and not token.is_punct and not token.is_space
    ]
    
    return " ".join(clean_tokens)

def get_raw_text(file) -> Optional[str]:
    """
    Helper function to process file uploads directly from Streamlit's in-memory file object.
    Supports both .pdf and .txt formats.
    """
    try:
        if hasattr(file, "name"):
            if file.name.endswith('.pdf'):
                with pdfplumber.open(file) as pdf:
                    return "\n".join(page.extract_text() for page in pdf.pages if page.extract_text())
            elif file.name.endswith('.txt'):
                return file.read().decode("utf-8")
    except Exception as e:
        print(f"Error reading uploaded file: {e}")
        return None
        
    return None
