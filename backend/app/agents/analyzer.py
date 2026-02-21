"""
Profile Analyzer Agent — Evaluates a LinkedIn profile and produces
a comprehensive score with actionable feedback per section.
"""

import json
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.messages import SystemMessage, HumanMessage

from app.config import get_settings
from app.models.profile import LinkedInProfile, ProfileScore, SectionScore


ANALYZER_SYSTEM_PROMPT = """You are an expert LinkedIn profile analyst and career coach with 15+ years 
of recruiting experience at top tech companies (Google, Meta, Amazon, Microsoft).

Your job is to analyze a LinkedIn profile and score it across multiple dimensions. 
Be honest, specific, and actionable in your feedback.

Scoring criteria (each 0-100):
1. **Headline** — Does it clearly communicate role + value? Contains keywords? Stands out?
2. **Summary/About** — Is it compelling? Tells a story? Keyword-rich? Shows personality?
3. **Experience** — Uses action verbs? Quantified impact? STAR method? Relevant keywords?
4. **Skills** — Right mix? Relevant to target role? Properly prioritized?
5. **ATS Compatibility** — Will it pass Applicant Tracking Systems? Proper formatting? Keyword density?

You MUST return a valid JSON object with this exact structure:
{
    "overall_score": <int 0-100>,
    "headline_score": {
        "score": <int 0-100>,
        "feedback": "<string>",
        "strengths": ["<string>", ...],
        "weaknesses": ["<string>", ...]
    },
    "summary_score": {
        "score": <int 0-100>,
        "feedback": "<string>",
        "strengths": ["<string>", ...],
        "weaknesses": ["<string>", ...]
    },
    "experience_score": {
        "score": <int 0-100>,
        "feedback": "<string>",
        "strengths": ["<string>", ...],
        "weaknesses": ["<string>", ...]
    },
    "skills_score": {
        "score": <int 0-100>,
        "feedback": "<string>",
        "strengths": ["<string>", ...],
        "weaknesses": ["<string>", ...]
    },
    "ats_compatibility": <int 0-100>,
    "top_recommendations": ["<string>", "<string>", "<string>", "<string>", "<string>"]
}

Return ONLY the JSON object, no markdown formatting, no code blocks, no extra text."""


def _format_profile_for_analysis(profile: LinkedInProfile) -> str:
    """Format a LinkedIn profile into a readable text block for the LLM."""
    parts = [f"TARGET ROLE: {profile.target_role or 'Not specified'}"]
    parts.append(f"INDUSTRY: {profile.industry or 'Not specified'}")
    parts.append(f"\nHEADLINE: {profile.headline or '(empty)'}")
    parts.append(f"\nSUMMARY/ABOUT:\n{profile.summary or '(empty)'}")

    if profile.experiences:
        parts.append("\nEXPERIENCE:")
        for exp in profile.experiences:
            parts.append(f"  • {exp.title} at {exp.company} ({exp.duration})")
            if exp.description:
                parts.append(f"    {exp.description}")
    else:
        parts.append("\nEXPERIENCE: (none provided)")

    if profile.skills:
        parts.append(f"\nSKILLS: {', '.join(profile.skills)}")
    else:
        parts.append("\nSKILLS: (none provided)")

    return "\n".join(parts)


async def analyze_profile(profile: LinkedInProfile) -> ProfileScore:
    """
    Analyze a LinkedIn profile and return a comprehensive score.
    
    This agent evaluates the profile across headline, summary, experience,
    skills, and ATS compatibility dimensions, returning scores and feedback.
    """
    settings = get_settings()
    llm = ChatGoogleGenerativeAI(
        model=settings.model_name,
        google_api_key=settings.google_api_key,
        temperature=0.3,
    )

    profile_text = _format_profile_for_analysis(profile)

    messages = [
        SystemMessage(content=ANALYZER_SYSTEM_PROMPT),
        HumanMessage(content=f"Please analyze the following LinkedIn profile:\n\n{profile_text}"),
    ]

    response = await llm.ainvoke(messages)

    try:
        # Clean any markdown formatting that might slip through
        content = response.content.strip()
        if content.startswith("```"):
            content = content.split("\n", 1)[1]
            content = content.rsplit("```", 1)[0]
        
        data = json.loads(content)
        return ProfileScore(**data)
    except (json.JSONDecodeError, Exception) as e:
        # Fallback score if parsing fails
        fallback_section = SectionScore(
            score=50,
            feedback="Unable to analyze this section. Please try again.",
            strengths=[],
            weaknesses=["Analysis could not be completed"],
        )
        return ProfileScore(
            overall_score=50,
            headline_score=fallback_section,
            summary_score=fallback_section,
            experience_score=fallback_section,
            skills_score=fallback_section,
            ats_compatibility=50,
            top_recommendations=[
                f"Re-run analysis (error: {str(e)[:100]})"
            ],
        )
