# Resume Skill Gap Analyzer using NLP 🎯

A professional, end-to-end NLP application that analyzes resumes against job descriptions to identify skill gaps and generate personalized learning roadmaps. 

This project demonstrates practical Natural Language Processing, Feature Engineering, and application design, built to mimic real-world ATS (Applicant Tracking Systems) workflows.

---

## 🌟 Key Features
- **Smart PDF Parsing:** Uses `pdfplumber` for highly accurate resume text extraction.
- **Rule-Based Skill Extraction:** Custom spaCy `EntityRuler` pipeline to identify Technical and Soft skills accurately.
- **TF-IDF & Cosine Similarity:** Computes a "Match Score" by comparing the vector representations of the resume and job description.
- **Gap Analysis & Roadmap:** Identifies missing skills and prioritizes them based on their frequency/importance in the Job Description.
- **Interactive UI & Reports:** Built with Streamlit and Plotly, allowing users to download PDF/JSON summary reports.

---

## 🏗️ Project Architecture & NLP Workflow

This project adheres to a clean, modular architecture separating extraction, preprocessing, modeling, and reporting.

1. **`app.py`**: The main Streamlit entry point and UI orchestrator.
2. **`src/text_processing.py`**: Handles raw text extraction from PDFs and applies NLP preprocessing (Tokenization, Lemmatization, Stop-word removal).
3. **`src/skill_extraction.py`**: Loads custom skill dictionaries and uses spaCy's `EntityRuler` to perform Named Entity Recognition (NER) for skills.
4. **`src/matching_and_analysis.py`**: Converts processed text to TF-IDF vectors, calculates Cosine Similarity, and performs Set operations for gap analysis.
5. **`utils/`**: Contains helper functions for frequency-based analytics (`analytics.py`) and PDF generation (`report_generator.py`).

---

## 🚀 Setup & Installation

**1. Clone the repository and navigate to the directory:**
```bash
git clone https://github.com/yourusername/resume-skill-analyzer.git
cd resume-skill-analyzer
```

**2. Create a virtual environment and install dependencies:**
```bash
python -m venv venv
source venv/bin/activate  # On Windows use: venv\Scripts\activate
pip install -r requirements.txt
```

**3. Download the required spaCy English language model:**
```bash
python -m spacy download en_core_web_sm
```

**4. Run the application:**
```bash
streamlit run app.py
```

---

## 💡 Interview Questions & Answers

If you are presenting this project in a technical interview, here are common questions and how to answer them:

**Q: Why did you use TF-IDF instead of advanced embeddings like Word2Vec or BERT?**
> **A:** In the context of resumes, exact keyword matching is often preferred by legacy ATS systems. TF-IDF is highly interpretable, fast, and effectively penalizes common words while highlighting unique skill keywords. While BERT captures semantic meaning (e.g., knowing that "React" and "Vue" are both frontend frameworks), it might falsely boost similarity when the job specifically demands "React".

**Q: How does your skill extraction logic work?**
> **A:** Instead of training a custom NER model from scratch (which requires massive labeled datasets), I used a **Rule-Based Approach** via spaCy's `EntityRuler`. I compiled a JSON dictionary of technical and soft skills and fed them into the pipeline. This guarantees high precision—if a skill exists in the text, it will definitely be flagged without ML hallucinations.

**Q: Explain the Text Preprocessing steps you used.**
> **A:** Before analysis, raw text is messy. I used spaCy to perform:
> 1. **Lowercasing:** To ensure uniform matching.
> 2. **Tokenization:** Breaking text into individual words.
> 3. **Stop-word & Punctuation Removal:** Stripping out words like "the", "and", etc.
> 4. **Lemmatization:** Converting words to their base dictionary form (e.g., "managing" becomes "manage"), ensuring consistency.

**Q: How did you prioritize the missing skills in the roadmap?**
> **A:** I used simple frequency analysis. Using Regular Expressions, the app counts how many times a missing skill appears in the Job Description. Skills appearing multiple times are flagged as "High Priority" because they are likely core requirements for the role.

---

## 🔮 Future Improvements
- **Semantic Matching:** Integrate a lightweight transformer model (like `Sentence-BERT`) to complement TF-IDF, allowing the system to understand that "Machine Learning" is related to "Deep Learning".
- **Database Integration:** Connect to PostgreSQL/MongoDB to save user profiles and track skill progression over time.
- **Web Scraping:** Add a feature to paste a LinkedIn/Indeed URL to automatically scrape the Job Description text.

---
*Created by [Your Name] - [LinkedIn Profile URL]*
