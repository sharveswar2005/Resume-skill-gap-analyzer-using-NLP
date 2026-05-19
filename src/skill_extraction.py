import spacy
from spacy.pipeline import EntityRuler
import json
import os
from typing import Set, Tuple

class SkillExtractor:
    """
    Extracts skills from text using Rule-Based NLP (spaCy EntityRuler).
    
    Interview Note (Why Rule-Based over Pure ML?):
    For exact skill matching (e.g., 'Python', 'React'), rule-based approaches 
    (like EntityRuler) are highly accurate and computationally cheaper than 
    training a custom Named Entity Recognition (NER) model from scratch. 
    It guarantees that if a skill exists in our dictionary, it will be found.
    """
    def __init__(self, skills_data_path: str):
        # Load spaCy model
        try:
            self.nlp = spacy.load("en_core_web_sm")
        except OSError:
            print("Warning: 'en_core_web_sm' model not found. Ensure it is installed.")
            self.nlp = spacy.blank("en")
        
        self.skills_data_path = skills_data_path
        
        # Add EntityRuler to the pipeline before the default NER component
        self.ruler = self.nlp.add_pipe("entity_ruler", before="ner")
        self._load_skills()

    def _load_skills(self):
        """
        Loads skills from a JSON dictionary and adds them to the EntityRuler patterns.
        """
        if not os.path.exists(self.skills_data_path):
            print(f"Error: Skills data not found at {self.skills_data_path}")
            return

        with open(self.skills_data_path, 'r') as f:
            data = json.load(f)
        
        patterns = []
        # Add technical skills pattern
        for skill in data.get("technical_skills", []):
            patterns.append({"label": "TECH_SKILL", "pattern": [{"LOWER": skill.lower()}]})
        
        # Add soft skills pattern
        for skill in data.get("soft_skills", []):
            patterns.append({"label": "SOFT_SKILL", "pattern": [{"LOWER": skill.lower()}]})
            
        self.ruler.add_patterns(patterns)

    def extract_skills(self, text: str) -> Set[str]:
        """
        Extracts all skills from the given text, regardless of category.
        """
        if not text:
            return set()
            
        doc = self.nlp(text)
        skills = {ent.text for ent in doc.ents if ent.label_ in ["TECH_SKILL", "SOFT_SKILL"]}
        
        return skills

    def get_categorized_skills(self, text: str) -> Tuple[Set[str], Set[str]]:
        """
        Extracts skills and separates them into Technical and Soft skills.
        Returns: (tech_skills, soft_skills)
        """
        if not text:
            return set(), set()
            
        doc = self.nlp(text)
        tech_skills = set()
        soft_skills = set()
        
        for ent in doc.ents:
            if ent.label_ == "TECH_SKILL":
                tech_skills.add(ent.text)
            elif ent.label_ == "SOFT_SKILL":
                soft_skills.add(ent.text)
                
        return tech_skills, soft_skills
