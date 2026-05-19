from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
from typing import Set, List, Dict

class MatchingAndAnalysis:
    """
    Handles similarity scoring and gap analysis between Resume and Job Description.
    """
    def __init__(self):
        # TF-IDF (Term Frequency-Inverse Document Frequency) Vectorizer
        # It converts text into numerical vectors, emphasizing unique/important words.
        self.vectorizer = TfidfVectorizer()

    def calculate_similarity(self, resume_text: str, jd_text: str) -> float:
        """
        Calculates cosine similarity between the resume and job description.
        
        Interview Note (TF-IDF vs Word Embeddings):
        TF-IDF is used here because it is simple, fast, and highly effective 
        for exact keyword matching which is crucial for resumes. Word embeddings 
        (like Word2Vec) capture semantic meaning better, but might falsely match 
        unrelated terms in a strict ATS environment.
        """
        if not resume_text or not jd_text:
            return 0.0
            
        # Fit and transform the texts into numerical vectors
        tfidf_matrix = self.vectorizer.fit_transform([resume_text, jd_text])
        
        # Calculate cosine similarity between the two vectors (Resume vs JD)
        similarity = cosine_similarity(tfidf_matrix[0:1], tfidf_matrix[1:2])
        
        # Convert the float value (0 to 1) to a percentage (0 to 100)
        return round(float(similarity[0][0]) * 100, 2)

    def analyze_gaps(self, resume_skills: Set[str], jd_skills: Set[str]) -> Dict:
        """
        Identifies exact matches and missing skills by comparing two sets.
        Demonstrates basic Set operations which are highly efficient O(1) lookups.
        """
        # Normalize to lowercase for accurate comparison
        res_skills_lower = {s.lower() for s in resume_skills}
        jd_skills_lower = {s.lower() for s in jd_skills}
        
        # Map back to original casing for clean display in UI
        jd_map = {s.lower(): s for s in jd_skills}
        
        # Intersection: Skills present in both sets
        matched_lower = res_skills_lower.intersection(jd_skills_lower)
        # Difference: Skills present in JD but missing in Resume
        missing_lower = jd_skills_lower.difference(res_skills_lower)
        
        matched = [jd_map[s] for s in matched_lower]
        missing = [jd_map[s] for s in missing_lower]
        
        return {
            "matched_skills": matched,
            "missing_skills": missing,
            "match_count": len(matched),
            "missing_count": len(missing)
        }
