"""
Skills Optimizer Agent — Analyzes current skills against target role requirements,
suggests additions/removals, and prioritizes for maximum recruiter visibility.
"""

import json
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.messages import SystemMessage, HumanMessage

from app.config import get_settings
from app.models.profile import LinkedInProfile, OptimizedSkills


SKILLS_SYSTEM_PROMPT = """You are an expert LinkedIn skills strategist and technical recruiter 
who knows exactly which skills drive recruiter search results and ATS matches.

Your optimization principles:
1. **LinkedIn allows up to 50 skills** — Use them strategically
2. **Top 3 skills get endorsements** — These should be the most impactful
3. **Match target role keywords** — Recruiters search by specific skill names
4. **Balance hard and soft skills** — 80% technical, 20% business/soft skills
5. **Use industry-standard terms** — "JavaScript" not "JS", "Machine Learning" not "ML"
6. **Remove outdated or irrelevant skills** — They dilute your profile
7. **Include adjacent skills** — Show breadth within your domain

For a Software Engineer target role, priority skills typically include:
- Core languages (Python, Java, JavaScript, TypeScript, Go, etc.)
- Frameworks (React, Node.js, Django, Spring, etc.)
- Cloud & DevOps (AWS, GCP, Docker, Kubernetes, CI/CD)
- Databases (PostgreSQL, MongoDB, Redis, etc.)
- Methodologies (Agile, Scrum, TDD, System Design)

You MUST return a valid JSON object with this exact structure:
{
    "recommended_skills": ["skill1", "skill2", ...],
    "skills_to_add": ["new_skill1", "new_skill2", ...],
    "skills_to_remove": ["old_skill1", "old_skill2", ...],
    "explanation": "<detailed explanation of the skill strategy>"
}

Order recommended_skills by priority (most important first — the top 3 will be featured).
Return ONLY the JSON object, no markdown formatting, no code blocks, no extra text."""


async def optimize_skills(profile: LinkedInProfile) -> OptimizedSkills:
    """
    Analyze current skills and produce an optimized skills list
    tailored to the target role with add/remove recommendations.
    """
    settings = get_settings()
    llm = ChatGoogleGenerativeAI(
        model=settings.model_name,
        google_api_key=settings.google_api_key,
        temperature=0.4,
    )

    context = (
        f"Current Skills: {', '.join(profile.skills) if profile.skills else '(none)'}\n"
        f"Target Role: {profile.target_role or 'Not specified'}\n"
        f"Industry: {profile.industry or 'Not specified'}\n"
    )
    if profile.experiences:
        context += "\nExperience context:\n"
        for exp in profile.experiences:
            context += f"  • {exp.title} at {exp.company}\n"
            if exp.description:
                context += f"    {exp.description[:200]}\n"

    messages = [
        SystemMessage(content=SKILLS_SYSTEM_PROMPT),
        HumanMessage(
            content=f"Optimize the LinkedIn skills for this profile:\n\n{context}"
        ),
    ]

    response = await llm.ainvoke(messages)

    try:
        content = response.content.strip()
        if content.startswith("```"):
            content = content.split("\n", 1)[1]
            content = content.rsplit("```", 1)[0]

        data = json.loads(content)
        return OptimizedSkills(**data)
    except (json.JSONDecodeError, Exception):
        return OptimizedSkills(
            recommended_skills=profile.skills if profile.skills else ["Programming"],
            skills_to_add=["Add relevant skills for your target role"],
            skills_to_remove=[],
            explanation="Optimization failed — please retry for AI-powered suggestions.",
        )
