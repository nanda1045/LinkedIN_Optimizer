"""
Headline Optimizer Agent — Generates compelling, keyword-rich LinkedIn headlines
tailored to the user's target role.
"""

import json
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.messages import SystemMessage, HumanMessage

from app.config import get_settings
from app.models.profile import LinkedInProfile, OptimizedHeadline


HEADLINE_SYSTEM_PROMPT = """You are an expert LinkedIn headline copywriter who has helped 10,000+ 
professionals land interviews at top companies.

A great LinkedIn headline should:
1. **Clearly state the role** — Recruiters search by job title
2. **Include high-value keywords** — ATS and LinkedIn search optimization
3. **Show unique value** — What sets this person apart
4. **Be concise** — LinkedIn headlines are max 220 characters
5. **Avoid generic phrases** — No "passionate", "results-driven", "team player"

Examples of GREAT headlines:
- "Senior Software Engineer | Building Scalable Distributed Systems | AWS · Python · Go | Ex-Google"
- "Full-Stack Developer | React & Node.js | Shipped products serving 10M+ users | Open Source Contributor"
- "ML Engineer → Turning Data into Products | PyTorch · LLMs · MLOps | 3x Revenue Impact at Series B Startup"

You MUST return a valid JSON object with this exact structure:
{
    "variants": ["<headline 1>", "<headline 2>", "<headline 3>"],
    "recommended": "<the best one>",
    "explanation": "<why these headlines are effective and what was changed>"
}

Return ONLY the JSON object, no markdown formatting, no code blocks, no extra text."""


async def optimize_headline(profile: LinkedInProfile) -> OptimizedHeadline:
    """
    Generate 3 optimized headline variants for a LinkedIn profile.
    
    Uses the user's current headline, experience, skills, and target role
    to create recruiter-optimized headlines with relevant keywords.
    """
    settings = get_settings()
    llm = ChatGoogleGenerativeAI(
        model=settings.model_name,
        google_api_key=settings.google_api_key,
        temperature=0.7,
    )

    context_parts = [
        f"Current Headline: {profile.headline or '(none)'}",
        f"Target Role: {profile.target_role or 'Not specified'}",
        f"Industry: {profile.industry or 'Not specified'}",
        f"Skills: {', '.join(profile.skills[:15]) if profile.skills else '(none)'}",
    ]
    if profile.experiences:
        exp = profile.experiences[0]
        context_parts.append(f"Most Recent Role: {exp.title} at {exp.company}")

    context = "\n".join(context_parts)

    messages = [
        SystemMessage(content=HEADLINE_SYSTEM_PROMPT),
        HumanMessage(
            content=f"Create 3 optimized LinkedIn headlines for this profile:\n\n{context}"
        ),
    ]

    response = await llm.ainvoke(messages)

    try:
        content = response.content.strip()
        if content.startswith("```"):
            content = content.split("\n", 1)[1]
            content = content.rsplit("```", 1)[0]

        data = json.loads(content)
        return OptimizedHeadline(**data)
    except (json.JSONDecodeError, Exception):
        return OptimizedHeadline(
            variants=[
                f"{profile.target_role} | {' · '.join(profile.skills[:3])}",
                profile.headline or "Software Professional",
                f"{profile.target_role} | Building impactful solutions",
            ],
            recommended=f"{profile.target_role} | {' · '.join(profile.skills[:3])}",
            explanation="Auto-generated fallback headlines. Please re-run for AI-optimized versions.",
        )
