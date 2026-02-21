"""
PDF Parser Service — Extracts LinkedIn profile data from a PDF export.

LinkedIn's "Save to PDF" produces a structured PDF. This service parses it
and extracts headline, summary, experience, skills, and other sections
into a LinkedInProfile model.
"""

import re
import pdfplumber
from io import BytesIO

from app.models.profile import LinkedInProfile, Experience


def parse_linkedin_pdf(pdf_bytes: bytes) -> LinkedInProfile:
    """
    Parse a LinkedIn PDF export and extract profile data.
    
    LinkedIn PDFs typically have sections:
    - Name (top)
    - Headline (right under name)
    - Summary / About
    - Experience (multiple entries)
    - Education
    - Skills
    
    Args:
        pdf_bytes: Raw bytes of the uploaded PDF file
    
    Returns:
        LinkedInProfile populated from the PDF content
    """
    pdf_file = BytesIO(pdf_bytes)
    
    all_text = ""
    with pdfplumber.open(pdf_file) as pdf:
        for page in pdf.pages:
            page_text = page.extract_text()
            if page_text:
                all_text += page_text + "\n"
    
    if not all_text.strip():
        return LinkedInProfile()
    
    lines = [line.strip() for line in all_text.split("\n") if line.strip()]
    
    # Parse sections from the PDF
    headline = _extract_headline(lines)
    summary = _extract_section(lines, ["Summary", "About"])
    experiences = _extract_experiences(lines)
    skills = _extract_skills(lines)
    
    return LinkedInProfile(
        headline=headline,
        summary=summary,
        experiences=experiences,
        skills=skills,
        target_role="",
        industry="",
    )


def _extract_headline(lines: list[str]) -> str:
    """
    Extract the headline — typically the 2nd or 3rd line in a LinkedIn PDF,
    right after the person's name.
    """
    if len(lines) < 2:
        return ""
    
    # LinkedIn PDFs: Line 0 = "Contact", Line 1+ = name or headline info
    # The headline is usually after the name and before any section headers
    # Skip common header lines
    skip_patterns = ["Contact", "www.linkedin.com", "linkedin.com", "Top Skills", "Languages", "Certifications"]
    
    # Find the first "real" content lines (name + headline)
    content_lines = []
    for line in lines:
        if any(pattern.lower() in line.lower() for pattern in skip_patterns):
            continue
        if line.startswith("http") or "@" in line:
            continue
        content_lines.append(line)
        if len(content_lines) >= 3:
            break
    
    # Usually: content_lines[0] = Name, content_lines[1] = Headline
    if len(content_lines) >= 2:
        return content_lines[1]
    return ""


def _extract_section(lines: list[str], section_names: list[str]) -> str:
    """
    Extract text from a named section (e.g. 'Summary', 'About').
    Returns all text between the section header and the next section.
    """
    known_sections = [
        "Summary", "About", "Experience", "Education", "Skills",
        "Licenses & Certifications", "Certifications", "Honors & Awards",
        "Awards", "Languages", "Volunteer Experience", "Projects",
        "Publications", "Courses", "Organizations", "Recommendations",
        "Honors-Awards", "Top Skills", "Contact",
    ]
    
    capturing = False
    captured = []
    
    for line in lines:
        # Check if this line is a section header
        is_section_header = any(
            line.strip().lower() == sect.lower() for sect in known_sections
        )
        
        if is_section_header:
            if any(line.strip().lower() == name.lower() for name in section_names):
                capturing = True
                continue
            elif capturing:
                break
        
        if capturing:
            captured.append(line)
    
    return "\n".join(captured).strip()


def _extract_experiences(lines: list[str]) -> list[Experience]:
    """
    Extract experience entries from the PDF.
    
    LinkedIn PDF experience format typically looks like:
    Experience
    Job Title
    Company Name
    Date Range
    Description...
    """
    known_sections = [
        "Summary", "About", "Experience", "Education", "Skills",
        "Licenses & Certifications", "Certifications", "Honors & Awards",
        "Awards", "Languages", "Volunteer Experience", "Projects",
        "Publications", "Courses", "Organizations", "Top Skills", "Contact",
    ]
    
    # Find the Experience section
    exp_start = None
    exp_end = None
    
    for i, line in enumerate(lines):
        if line.strip().lower() == "experience":
            exp_start = i + 1
        elif exp_start is not None and any(
            line.strip().lower() == sect.lower() for sect in known_sections
            if sect.lower() != "experience"
        ):
            exp_end = i
            break
    
    if exp_start is None:
        return []
    
    if exp_end is None:
        exp_end = len(lines)
    
    exp_lines = lines[exp_start:exp_end]
    
    # Parse experience entries
    # Date pattern to detect duration lines
    date_pattern = re.compile(
        r"(January|February|March|April|May|June|July|August|September|October|November|December|"
        r"Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec|"
        r"\d{4})\s*[-–—to]+\s*(Present|"
        r"January|February|March|April|May|June|July|August|September|October|November|December|"
        r"Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec|"
        r"\d{4})",
        re.IGNORECASE,
    )
    
    experiences = []
    current_exp: dict = {}
    description_lines: list[str] = []
    
    for line in exp_lines:
        is_date = date_pattern.search(line) is not None
        
        if is_date:
            # This looks like a date line — finalize the previous entry's header
            if current_exp:
                current_exp["duration"] = line.strip()
            else:
                current_exp = {"title": "", "company": "", "duration": line.strip()}
        elif current_exp and current_exp.get("duration"):
            # After the date, everything is description until next entry
            description_lines.append(line)
        elif not current_exp:
            # First line after "Experience" section = job title
            current_exp = {"title": line.strip(), "company": "", "duration": ""}
        elif current_exp and not current_exp.get("company"):
            # Second line = company
            current_exp["company"] = line.strip()
        elif current_exp and not current_exp.get("duration"):
            # Could be location or another detail before date
            # Check if it looks like a company (if company not set yet)
            current_exp["company"] = (
                current_exp.get("company", "") + " " + line.strip()
            ).strip()
    
    # Save last experience
    if current_exp and current_exp.get("title"):
        experiences.append(
            Experience(
                title=current_exp.get("title", ""),
                company=current_exp.get("company", ""),
                duration=current_exp.get("duration", ""),
                description="\n".join(description_lines).strip(),
            )
        )
    
    # If we couldn't parse structured entries, return the whole block as one
    if not experiences and exp_lines:
        full_text = "\n".join(exp_lines).strip()
        experiences.append(
            Experience(
                title="Experience",
                company="(Extracted from PDF)",
                duration="",
                description=full_text,
            )
        )
    
    return experiences


def _extract_skills(lines: list[str]) -> list[str]:
    """
    Extract skills from the PDF. LinkedIn PDFs often have a 'Top Skills'
    section in the sidebar or a 'Skills' section in the body.
    """
    skills = []
    
    # Try "Top Skills" section first (sidebar format)
    top_skills_section = _extract_section(lines, ["Top Skills"])
    if top_skills_section:
        for line in top_skills_section.split("\n"):
            skill = line.strip().strip("•·-").strip()
            if skill and len(skill) < 60:
                skills.append(skill)
    
    # Also try "Skills" section
    skills_section = _extract_section(lines, ["Skills"])
    if skills_section:
        for line in skills_section.split("\n"):
            skill = line.strip().strip("•·-").strip()
            if skill and len(skill) < 60 and skill not in skills:
                skills.append(skill)
    
    return skills
