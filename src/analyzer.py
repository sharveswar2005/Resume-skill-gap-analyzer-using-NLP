from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
from typing import Set, List, Dict

class Analyzer:
    def __init__(self):
        self.vectorizer = TfidfVectorizer()

    def calculate_similarity(self, resume_text: str, jd_text: str) -> float:
        """Calculates cosine similarity between resume and job description."""
        if not resume_text or not jd_text:
            return 0.0
            
        tfidf_matrix = self.vectorizer.fit_transform([resume_text, jd_text])
        similarity = cosine_similarity(tfidf_matrix[0:1], tfidf_matrix[1:2])
        
        # Convert to percentage
        return round(float(similarity[0][0]) * 100, 2)

    def analyze_gaps(self, resume_skills: Set[str], jd_skills: Set[str]) -> Dict:
        """
        Identifies matched and missing skills.
        """
        # Normalize for comparison
        res_skills_lower = {s.lower() for s in resume_skills}
        jd_skills_lower = {s.lower() for s in jd_skills}
        
        # To preserve case for display, we map lower back to original
        res_map = {s.lower(): s for s in resume_skills}
        jd_map = {s.lower(): s for s in jd_skills}
        
        matched_lower = res_skills_lower.intersection(jd_skills_lower)
        missing_lower = jd_skills_lower.difference(res_skills_lower)
        
        matched = [jd_map[s] for s in matched_lower]
        missing = [jd_map[s] for s in missing_lower]
        
        return {
            "matched_skills": matched,
            "missing_skills": missing,
            "match_count": len(matched),
            "missing_count": len(missing)
        }

    def generate_recommendations(self, missing_skills: List[str]) -> List[str]:
        """Generates simple recommendations based on missing skills."""
        if not missing_skills:
            return ["Excellent! Your skills align perfectly with the job requirements."]
            
        recommendations = [f"Focus on learning: {skill}" for skill in missing_skills]
        return recommendations
