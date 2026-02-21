"""
Experience Enhancer Agent — Transforms work experience descriptions into
impact-driven, keyword-rich bullet points using the STAR method.
"""

import json
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.messages import SystemMessage, HumanMessage

from app.config import get_settings
from app.models.profile import LinkedInProfile, OptimizedExperience


EXPERIENCE_SYSTEM_PROMPT = """You are an expert resume and LinkedIn profile writer who specializes 
in transforming bland job descriptions into powerful, recruiter-attracting bullet points.

Your optimization principles:
1. **Start with strong action verbs** — Led, Built, Designed, Shipped, Optimized, Reduced, Scaled
2. **Quantify impact** — Numbers, percentages, dollar amounts, user counts
3. **Use the STAR method** — Situation → Task → Action → Result
4. **Include relevant keywords** — Technologies, methodologies, tools
5. **Show scope** — Team size, user base, system scale
6. **Focus on achievements, not responsibilities** — "Increased revenue 40%" not "Responsible for revenue"
7. **Each bullet: 1-2 lines max** — Concise and scannable

Examples of great experience bullet points:
- "Architected microservices migration for a monolithic Java app, reducing deployment time by 70% and enabling 3x faster feature releases across 5 engineering teams"
- "Built real-time data pipeline processing 2M+ events/day using Kafka and Spark, cutting data latency from 4 hours to under 5 minutes"
- "Led cross-functional team of 8 to deliver ML-powered recommendation engine, increasing user engagement by 35% and driving $2.4M incremental ARR"

For EACH experience entry, you MUST return valid JSON. Return a JSON array:
[
    {
        "title": "<job title>",
        "company": "<company name>",
        "optimized_description": "<enhanced bullet points, separated by newlines>",
        "changes_made": ["<change 1>", "<change 2>", ...]
    }
]

Return ONLY the JSON array, no markdown formatting, no code blocks, no extra text."""


async def optimize_experience(profile: LinkedInProfile) -> list[OptimizedExperience]:
    """
    Enhance all experience entries with impact metrics, action verbs,
    and relevant keywords using the STAR method.
    """
    if not profile.experiences:
        return []

    settings = get_settings()
    llm = ChatGoogleGenerativeAI(
        model=settings.model_name,
        google_api_key=settings.google_api_key,
        temperature=0.5,
    )

    experiences_text = []
    for exp in profile.experiences:
        experiences_text.append(
            f"Title: {exp.title}\n"
            f"Company: {exp.company}\n"
            f"Duration: {exp.duration}\n"
            f"Description: {exp.description or '(no description provided)'}\n"
        )

    context = (
        f"Target Role: {profile.target_role or 'Not specified'}\n"
        f"Industry: {profile.industry or 'Not specified'}\n"
        f"Skills: {', '.join(profile.skills[:15]) if profile.skills else '(none)'}\n\n"
        f"EXPERIENCES TO OPTIMIZE:\n\n" + "\n---\n".join(experiences_text)
    )

    messages = [
        SystemMessage(content=EXPERIENCE_SYSTEM_PROMPT),
        HumanMessage(
            content=f"Optimize these LinkedIn experience entries:\n\n{context}"
        ),
    ]

    response = await llm.ainvoke(messages)

    try:
        content = response.content.strip()
        if content.startswith("```"):
            content = content.split("\n", 1)[1]
            content = content.rsplit("```", 1)[0]

        data = json.loads(content)
        return [OptimizedExperience(**item) for item in data]
    except (json.JSONDecodeError, Exception):
        # Return original experiences as fallback
        return [
            OptimizedExperience(
                title=exp.title,
                company=exp.company,
                optimized_description=exp.description or "No description provided",
                changes_made=["Optimization failed — please retry"],
            )
            for exp in profile.experiences
        ]
