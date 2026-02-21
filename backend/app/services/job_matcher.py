"""
Job Matcher Service — Parses job descriptions, extracts keywords,
and compares against a LinkedIn profile to identify gaps.
"""

import json
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.messages import SystemMessage, HumanMessage

from app.config import get_settings
from app.models.profile import LinkedInProfile, JobMatchResult


JOB_MATCHER_SYSTEM_PROMPT = """You are an expert ATS (Applicant Tracking System) analyst and technical recruiter.
Your job is to compare a candidate's LinkedIn profile against a job description and identify:

1. **Matching keywords** — Skills, technologies, and qualifications already in the profile
2. **Missing keywords** — Critical terms from the job description NOT in the profile
3. **Match score** — How well the profile matches the job requirements (0-100)
4. **Specific recommendations** — Exactly what to add/change to improve the match

Be thorough in keyword extraction. Consider:
- Technical skills (languages, frameworks, tools)
- Soft skills mentioned in the job description
- Industry-specific terminology
- Required certifications or qualifications
- Experience level requirements

You MUST return a valid JSON object with this exact structure:
{
    "match_score": <int 0-100>,
    "matching_keywords": ["keyword1", "keyword2", ...],
    "missing_keywords": ["keyword1", "keyword2", ...],
    "recommendations": ["recommendation1", "recommendation2", ...]
}

Return ONLY the JSON object, no markdown formatting, no code blocks, no extra text."""


async def match_job(
    profile: LinkedInProfile, job_description: str
) -> JobMatchResult:
    """
    Compare a LinkedIn profile against a job description.
    
    Extracts keywords from both, identifies gaps, and produces
    a match score with actionable recommendations.
    """
    settings = get_settings()
    llm = ChatGoogleGenerativeAI(
        model=settings.model_name,
        google_api_key=settings.google_api_key,
        temperature=0.3,
    )

    profile_text = (
        f"Headline: {profile.headline}\n"
        f"Summary: {profile.summary}\n"
        f"Skills: {', '.join(profile.skills) if profile.skills else '(none)'}\n"
    )
    if profile.experiences:
        profile_text += "\nExperience:\n"
        for exp in profile.experiences:
            profile_text += f"  • {exp.title} at {exp.company}: {exp.description}\n"

    messages = [
        SystemMessage(content=JOB_MATCHER_SYSTEM_PROMPT),
        HumanMessage(
            content=(
                f"CANDIDATE PROFILE:\n{profile_text}\n\n"
                f"JOB DESCRIPTION:\n{job_description}"
            )
        ),
    ]

    response = await llm.ainvoke(messages)

    try:
        content = response.content.strip()
        if content.startswith("```"):
            content = content.split("\n", 1)[1]
            content = content.rsplit("```", 1)[0]

        data = json.loads(content)
        return JobMatchResult(**data)
    except (json.JSONDecodeError, Exception):
        return JobMatchResult(
            match_score=0,
            matching_keywords=[],
            missing_keywords=[],
            recommendations=["Unable to analyze job match — please retry"],
        )
