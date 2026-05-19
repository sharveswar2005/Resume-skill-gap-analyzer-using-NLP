import json
from fpdf import FPDF
from datetime import datetime

class ResumeReport(FPDF):
    """
    Custom PDF class extending FPDF to include standard headers and footers.
    """
    def header(self):
        self.set_font('Arial', 'B', 15)
        # Add a title at the top of every page
        self.cell(0, 10, 'Resume Skill Gap Analysis Report', 0, 1, 'C')
        self.ln(10)

    def footer(self):
        # Position at 1.5 cm from bottom
        self.set_y(-15)
        self.set_font('Arial', 'I', 8)
        # Add page number and timestamp
        self.cell(0, 10, f'Page {self.page_no()} | Generated on {datetime.now().strftime("%Y-%m-%d %H:%M")}', 0, 0, 'C')

def generate_pdf_report(data: dict) -> bytes:
    """
    Generates a structured PDF report containing analysis results and recommendations.
    Returns raw bytes to be served via Streamlit download button.
    """
    pdf = ResumeReport()
    pdf.add_page()
    pdf.set_font("Arial", size=12)

    # Section 1: Executive Summary
    pdf.set_font("Arial", 'B', 14)
    pdf.cell(0, 10, "1. Executive Summary", 0, 1)
    pdf.set_font("Arial", size=12)
    pdf.cell(0, 10, f"Match Score: {data.get('score', 0)}%", 0, 1)
    pdf.cell(0, 10, f"Matched Skills: {len(data.get('matched_skills', []))}", 0, 1)
    pdf.cell(0, 10, f"Missing Skills: {len(data.get('missing_skills', []))}", 0, 1)
    pdf.ln(5)

    # Section 2: Matched Skills
    pdf.set_font("Arial", 'B', 14)
    pdf.cell(0, 10, "2. Matched Skills", 0, 1)
    pdf.set_font("Arial", size=12)
    matched = ", ".join(data.get('matched_skills', []))
    pdf.multi_cell(0, 10, matched if matched else "None")
    pdf.ln(5)

    # Section 3: Missing Skills (Gap)
    pdf.set_font("Arial", 'B', 14)
    pdf.cell(0, 10, "3. Missing Skills", 0, 1)
    pdf.set_font("Arial", size=12)
    missing = ", ".join(data.get('missing_skills', []))
    pdf.multi_cell(0, 10, missing if missing else "None")
    pdf.ln(5)

    # Section 4: Roadmap
    pdf.set_font("Arial", 'B', 14)
    pdf.cell(0, 10, "4. Recommended Roadmap", 0, 1)
    pdf.set_font("Arial", size=12)
    roadmap = data.get('roadmap', {})
    
    if not roadmap:
        pdf.cell(0, 10, "No major gaps identified. Excellent fit!", 0, 1)
    else:
        for category, skills in roadmap.items():
            pdf.set_font("Arial", 'B', 12)
            pdf.cell(0, 10, category, 0, 1)
            pdf.set_font("Arial", size=12)
            pdf.multi_cell(0, 10, ", ".join(skills))
            pdf.ln(2)
    
    return bytes(pdf.output(dest='S'))

def generate_json_summary(data: dict) -> str:
    """
    Generates a structured JSON string of the analysis results.
    Useful for API-like responses or machine-readable exports.
    """
    summary = {
        "analysis_date": datetime.now().isoformat(),
        "score": data.get('score'),
        "metrics": {
            "matched_count": len(data.get('matched_skills', [])),
            "missing_count": len(data.get('missing_skills', []))
        },
        "matched_skills": data.get('matched_skills'),
        "missing_skills": data.get('missing_skills'),
        "recommendations": data.get('roadmap')
    }
    return json.dumps(summary, indent=4)
