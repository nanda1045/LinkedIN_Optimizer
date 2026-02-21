"""
Pydantic data models for LinkedIn profile data, optimization results, and scoring.
"""

from pydantic import BaseModel, Field
from typing import Optional


class Experience(BaseModel):
    """A single work experience entry."""

    title: str = Field(..., description="Job title")
    company: str = Field(..., description="Company name")
    duration: str = Field(default="", description="Duration, e.g. 'Jan 2023 - Present'")
    description: str = Field(default="", description="Role description and bullet points")


class LinkedInProfile(BaseModel):
    """Input schema representing a user's current LinkedIn profile."""

    headline: str = Field(default="", description="Current LinkedIn headline")
    summary: str = Field(default="", description="Current About/Summary section")
    experiences: list[Experience] = Field(default_factory=list, description="Work experiences")
    skills: list[str] = Field(default_factory=list, description="Listed skills")
    target_role: str = Field(default="", description="Desired target role, e.g. 'Senior Software Engineer'")
    industry: str = Field(default="", description="Target industry, e.g. 'Technology'")


class SectionScore(BaseModel):
    """Score for an individual profile section."""

    score: int = Field(..., ge=0, le=100, description="Score out of 100")
    feedback: str = Field(default="", description="Specific feedback for this section")
    strengths: list[str] = Field(default_factory=list, description="What's working well")
    weaknesses: list[str] = Field(default_factory=list, description="Areas to improve")


class ProfileScore(BaseModel):
    """Complete scoring breakdown of a LinkedIn profile."""

    overall_score: int = Field(..., ge=0, le=100, description="Overall profile score")
    headline_score: SectionScore
    summary_score: SectionScore
    experience_score: SectionScore
    skills_score: SectionScore
    ats_compatibility: int = Field(
        ..., ge=0, le=100, description="ATS compatibility score"
    )
    top_recommendations: list[str] = Field(
        default_factory=list, description="Top 5 priority recommendations"
    )


class OptimizedHeadline(BaseModel):
    """Optimized headline suggestions."""

    variants: list[str] = Field(
        ..., description="3 optimized headline options"
    )
    recommended: str = Field(..., description="The top recommended headline")
    explanation: str = Field(
        default="", description="Why these headlines are more effective"
    )


class OptimizedSummary(BaseModel):
    """Optimized About/Summary section."""

    optimized_text: str = Field(..., description="Rewritten summary text")
    key_changes: list[str] = Field(
        default_factory=list, description="List of key changes made"
    )
    keywords_added: list[str] = Field(
        default_factory=list, description="Keywords integrated into the summary"
    )


class OptimizedExperience(BaseModel):
    """Optimized experience entry."""

    title: str = Field(..., description="Job title")
    company: str = Field(..., description="Company name")
    optimized_description: str = Field(
        ..., description="Enhanced description with impact metrics"
    )
    changes_made: list[str] = Field(
        default_factory=list, description="Summary of improvements"
    )


class OptimizedSkills(BaseModel):
    """Optimized skills section."""

    recommended_skills: list[str] = Field(
        ..., description="Recommended final skills list (ordered by priority)"
    )
    skills_to_add: list[str] = Field(
        default_factory=list, description="New skills to add"
    )
    skills_to_remove: list[str] = Field(
        default_factory=list, description="Skills to consider removing"
    )
    explanation: str = Field(
        default="", description="Why these skill changes are recommended"
    )


class JobMatchResult(BaseModel):
    """Result of comparing a profile against a job description."""

    match_score: int = Field(..., ge=0, le=100, description="Match percentage")
    matching_keywords: list[str] = Field(
        default_factory=list, description="Keywords already in profile"
    )
    missing_keywords: list[str] = Field(
        default_factory=list, description="Important keywords missing from profile"
    )
    recommendations: list[str] = Field(
        default_factory=list, description="Specific suggestions to improve match"
    )


class OptimizationResult(BaseModel):
    """Complete optimization result combining all agent outputs."""

    profile_score: ProfileScore
    headline: OptimizedHeadline
    summary: OptimizedSummary
    experiences: list[OptimizedExperience] = Field(default_factory=list)
    skills: OptimizedSkills
    job_match: Optional[JobMatchResult] = None
    overall_summary: str = Field(
        default="",
        description="High-level summary of all optimizations and expected impact",
    )
