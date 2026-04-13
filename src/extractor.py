import spacy
from spacy.pipeline import EntityRuler
import json
import os
from typing import Set

class SkillExtractor:
    def __init__(self, skills_data_path: str):
        # Load spaCy model
        try:
            self.nlp = spacy.load("en_core_web_sm")
        except OSError:
            # Fallback if model not installed (though it should be)
            self.nlp = spacy.blank("en")
        
        self.skills_data_path = skills_data_path
        self.ruler = self.nlp.add_pipe("entity_ruler", before="ner")
        self._load_skills()

    def _load_skills(self):
        """Loads skills from JSON and adds them to the EntityRuler."""
        if not os.path.exists(self.skills_data_path):
            print(f"Warning: Skills data not found at {self.skills_data_path}")
            return

        with open(self.skills_data_path, 'r') as f:
            data = json.load(f)
        
        patterns = []
        # Add technical skills
        for skill in data.get("technical_skills", []):
            patterns.append({"label": "SKILL", "pattern": [{"LOWER": skill.lower()}]})
        
        # Add soft skills
        for skill in data.get("soft_skills", []):
            patterns.append({"label": "SOFT_SKILL", "pattern": [{"LOWER": skill.lower()}]})
            
        self.ruler.add_patterns(patterns)

    def extract_skills(self, text: str) -> Set[str]:
        """Extracts skills from text using the configured spaCy pipeline."""
        if not text:
            return set()
            
        doc = self.nlp(text)
        skills = set()
        for ent in doc.ents:
            if ent.label_ in ["SKILL", "SOFT_SKILL"]:
                skills.add(ent.text)
        
        # Additional cleanup: normalize string case for consistent sets
        # But we might want to preserve the original display name from the dictionary
        return skills

    def get_categorized_skills(self, text: str):
        """Extracts skills and returns them grouped by category."""
        doc = self.nlp(text)
        tech_skills = set()
        soft_skills = set()
        
        for ent in doc.ents:
            if ent.label_ == "SKILL":
                tech_skills.add(ent.text)
            elif ent.label_ == "SOFT_SKILL":
                soft_skills.add(ent.text)
                
        return tech_skills, soft_skills
