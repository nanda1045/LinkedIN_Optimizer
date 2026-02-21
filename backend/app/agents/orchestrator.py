"""
LangGraph Orchestrator — Coordinates the multi-agent workflow for LinkedIn profile optimization.

Flow: Analyze → Optimize Headline → Optimize Summary → Optimize Experience → Optimize Skills → Compile

Uses LangGraph StateGraph to manage agent execution and state transitions.
"""

from typing import Any, TypedDict
from langgraph.graph import StateGraph, END

from app.models.profile import (
    LinkedInProfile,
    ProfileScore,
    OptimizedHeadline,
    OptimizedSummary,
    OptimizedExperience,
    OptimizedSkills,
    OptimizationResult,
    JobMatchResult,
)
from app.agents.analyzer import analyze_profile
from app.agents.headline import optimize_headline
from app.agents.summary import optimize_summary
from app.agents.experience import optimize_experience
from app.agents.skills import optimize_skills


class AgentState(TypedDict):
    """State shared across all agents in the pipeline."""

    profile: LinkedInProfile
    profile_score: ProfileScore | None
    optimized_headline: OptimizedHeadline | None
    optimized_summary: OptimizedSummary | None
    optimized_experiences: list[OptimizedExperience]
    optimized_skills: OptimizedSkills | None
    job_match: JobMatchResult | None
    result: OptimizationResult | None
    current_step: str
    errors: list[str]


async def analyze_node(state: AgentState) -> dict[str, Any]:
    """Node 1: Analyze the profile and produce scores."""
    try:
        score = await analyze_profile(state["profile"])
        return {"profile_score": score, "current_step": "analyze_complete"}
    except Exception as e:
        return {
            "errors": state.get("errors", []) + [f"Analyzer error: {str(e)}"],
            "current_step": "analyze_failed",
        }


async def headline_node(state: AgentState) -> dict[str, Any]:
    """Node 2: Optimize the headline."""
    try:
        headline = await optimize_headline(state["profile"])
        return {"optimized_headline": headline, "current_step": "headline_complete"}
    except Exception as e:
        return {
            "errors": state.get("errors", []) + [f"Headline error: {str(e)}"],
            "current_step": "headline_failed",
        }


async def summary_node(state: AgentState) -> dict[str, Any]:
    """Node 3: Optimize the summary."""
    try:
        summary = await optimize_summary(state["profile"])
        return {"optimized_summary": summary, "current_step": "summary_complete"}
    except Exception as e:
        return {
            "errors": state.get("errors", []) + [f"Summary error: {str(e)}"],
            "current_step": "summary_failed",
        }


async def experience_node(state: AgentState) -> dict[str, Any]:
    """Node 4: Optimize experience entries."""
    try:
        experiences = await optimize_experience(state["profile"])
        return {
            "optimized_experiences": experiences,
            "current_step": "experience_complete",
        }
    except Exception as e:
        return {
            "errors": state.get("errors", []) + [f"Experience error: {str(e)}"],
            "current_step": "experience_failed",
        }


async def skills_node(state: AgentState) -> dict[str, Any]:
    """Node 5: Optimize skills."""
    try:
        skills_result = await optimize_skills(state["profile"])
        return {"optimized_skills": skills_result, "current_step": "skills_complete"}
    except Exception as e:
        return {
            "errors": state.get("errors", []) + [f"Skills error: {str(e)}"],
            "current_step": "skills_failed",
        }


async def compile_node(state: AgentState) -> dict[str, Any]:
    """Node 6: Compile all agent outputs into the final OptimizationResult."""
    from app.models.profile import SectionScore

    # Build fallbacks for any failed agents
    fallback_section = SectionScore(
        score=0,
        feedback="This section could not be analyzed.",
        strengths=[],
        weaknesses=["Analysis unavailable"],
    )

    profile_score = state.get("profile_score") or ProfileScore(
        overall_score=0,
        headline_score=fallback_section,
        summary_score=fallback_section,
        experience_score=fallback_section,
        skills_score=fallback_section,
        ats_compatibility=0,
        top_recommendations=["Re-run analysis"],
    )

    headline = state.get("optimized_headline") or OptimizedHeadline(
        variants=["Unable to generate"],
        recommended="Unable to generate",
        explanation="Headline optimization failed",
    )

    summary = state.get("optimized_summary") or OptimizedSummary(
        optimized_text="Unable to generate",
        key_changes=[],
        keywords_added=[],
    )

    experiences = state.get("optimized_experiences", [])

    skills_result = state.get("optimized_skills") or OptimizedSkills(
        recommended_skills=[],
        skills_to_add=[],
        skills_to_remove=[],
        explanation="Skills optimization failed",
    )

    # Create overall summary
    errors = state.get("errors", [])
    if errors:
        overall = f"Optimization completed with some issues: {'; '.join(errors)}"
    else:
        score = profile_score.overall_score
        overall = (
            f"Profile optimization complete! Your profile scored {score}/100. "
            f"We've optimized your headline, summary, {len(experiences)} experience entries, "
            f"and skills section. Apply these changes to see improved recruiter visibility "
            f"and ATS compatibility."
        )

    result = OptimizationResult(
        profile_score=profile_score,
        headline=headline,
        summary=summary,
        experiences=experiences,
        skills=skills_result,
        job_match=state.get("job_match"),
        overall_summary=overall,
    )

    return {"result": result, "current_step": "complete"}


def build_optimization_graph() -> StateGraph:
    """
    Build the LangGraph state graph for the optimization pipeline.
    
    Flow:
        analyze → headline → summary → experience → skills → compile → END
    """
    workflow = StateGraph(AgentState)

    # Add nodes
    workflow.add_node("analyze", analyze_node)
    workflow.add_node("headline", headline_node)
    workflow.add_node("summary", summary_node)
    workflow.add_node("experience", experience_node)
    workflow.add_node("skills", skills_node)
    workflow.add_node("compile", compile_node)

    # Define edges (sequential pipeline)
    workflow.set_entry_point("analyze")
    workflow.add_edge("analyze", "headline")
    workflow.add_edge("headline", "summary")
    workflow.add_edge("summary", "experience")
    workflow.add_edge("experience", "skills")
    workflow.add_edge("skills", "compile")
    workflow.add_edge("compile", END)

    return workflow


async def run_optimization(
    profile: LinkedInProfile,
    job_match: JobMatchResult | None = None,
) -> OptimizationResult:
    """
    Run the full optimization pipeline on a LinkedIn profile.
    
    This is the main entry point for the orchestrator. It compiles the
    LangGraph workflow, initializes state, and executes all agents.
    
    Args:
        profile: The LinkedIn profile to optimize
        job_match: Optional pre-computed job match result
    
    Returns:
        OptimizationResult with all optimized sections and scores
    """
    workflow = build_optimization_graph()
    app = workflow.compile()

    initial_state: AgentState = {
        "profile": profile,
        "profile_score": None,
        "optimized_headline": None,
        "optimized_summary": None,
        "optimized_experiences": [],
        "optimized_skills": None,
        "job_match": job_match,
        "result": None,
        "current_step": "starting",
        "errors": [],
    }

    final_state = await app.ainvoke(initial_state)
    return final_state["result"]
