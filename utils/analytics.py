import re
from typing import Set, List, Dict
from collections import Counter

def calculate_skill_importance(jd_text: str, extracted_skills: Set[str]) -> Dict[str, float]:
    """
    Ranks skills by frequency in the job description.
    """
    if not jd_text or not extracted_skills:
        return {}
    
    # Normalize JD text
    text_lower = jd_text.lower()
    importance = {}
    
    for skill in extracted_skills:
        # Simple frequency count of skill occurrences in JD
        # Use regex to find whole words only
        pattern = r'\b' + re.escape(skill.lower()) + r'\b'
        count = len(re.findall(pattern, text_lower))
        importance[skill] = count
    
    return importance

def categorize_skill_level(skill: str, importance: int) -> str:
    """
    Heuristic to categorize skill level based on frequency or importance in JD.
    """
    if importance >= 3:
        return "Advanced"
    elif importance == 2:
        return "Intermediate"
    else:
        return "Beginner"

def get_actionable_roadmap(missing_skills: List[str], importance_dict: Dict[str, int]) -> Dict[str, List[str]]:
    """
    Groups missing skills into categorical roadmap sections.
    """
    roadmap = {
        "High Priority (Learn These First)": [],
        "Medium Priority": [],
        "Secondary Skills": []
    }
    
    for skill in missing_skills:
        imp = importance_dict.get(skill, 0)
        if imp >= 3:
            roadmap["High Priority (Learn These First)"].append(skill)
        elif imp >= 1:
            roadmap["Medium Priority"].append(skill)
        else:
            roadmap["Secondary Skills"].append(skill)
            
    # Remove empty categories
    return {k: v for k, v in roadmap.items() if v}
