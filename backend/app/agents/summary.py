"""
Summary Rewriter Agent — Transforms the LinkedIn About section into
a compelling, keyword-optimized narrative.
"""

import json
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.messages import SystemMessage, HumanMessage

from app.config import get_settings
from app.models.profile import LinkedInProfile, OptimizedSummary


SUMMARY_SYSTEM_PROMPT = """You are an expert LinkedIn content strategist who specializes in writing 
compelling About/Summary sections that convert profile visitors into connections and recruiter outreach.

A great LinkedIn summary should:
1. **Hook in the first 3 lines** — This is what shows before "...see more"
2. **Tell a professional story** — Not a resume dump, but a narrative
3. **Include target keywords naturally** — For search visibility
4. **Show personality and passion** — What drives this person
5. **End with a call to action** — What the reader should do next
6. **Be 150-300 words** — Long enough to be substantive, short enough to be read
7. **Use line breaks and formatting** — Easy to scan on mobile

Structure to follow:
- Line 1-3: Powerful hook / value proposition
- Body: Professional journey, key achievements, what excites them
- Keywords section: Naturally weave in role-relevant keywords
- Closing: Call to action (open to opportunities, collaboration, etc.)

You MUST return a valid JSON object with this exact structure:
{
    "optimized_text": "<the rewritten summary text>",
    "key_changes": ["<change 1>", "<change 2>", ...],
    "keywords_added": ["<keyword 1>", "<keyword 2>", ...]
}

Return ONLY the JSON object, no markdown formatting, no code blocks, no extra text."""


async def optimize_summary(profile: LinkedInProfile) -> OptimizedSummary:
    """
    Rewrite the LinkedIn About section with a compelling narrative,
    integrated keywords, and recruiter-friendly structure.
    """
    settings = get_settings()
    llm = ChatGoogleGenerativeAI(
        model=settings.model_name,
        google_api_key=settings.google_api_key,
        temperature=0.7,
    )

    context_parts = [
        f"Current Summary:\n{profile.summary or '(empty — write from scratch)'}",
        f"\nTarget Role: {profile.target_role or 'Not specified'}",
        f"Industry: {profile.industry or 'Not specified'}",
        f"Skills: {', '.join(profile.skills[:15]) if profile.skills else '(none)'}",
    ]
    if profile.experiences:
        context_parts.append("\nExperience:")
        for exp in profile.experiences:
            context_parts.append(f"  • {exp.title} at {exp.company} ({exp.duration})")
            if exp.description:
                context_parts.append(f"    {exp.description}")

    context = "\n".join(context_parts)

    messages = [
        SystemMessage(content=SUMMARY_SYSTEM_PROMPT),
        HumanMessage(
            content=f"Rewrite the LinkedIn summary for this profile:\n\n{context}"
        ),
    ]

    response = await llm.ainvoke(messages)

    try:
        content = response.content.strip()
        if content.startswith("```"):
            content = content.split("\n", 1)[1]
            content = content.rsplit("```", 1)[0]

        data = json.loads(content)
        return OptimizedSummary(**data)
    except (json.JSONDecodeError, Exception):
        return OptimizedSummary(
            optimized_text=profile.summary or "Please re-run optimization for AI-generated summary.",
            key_changes=["Optimization failed — please retry"],
            keywords_added=[],
        )
