"""
API routes for LinkedIn profile optimization.
"""

from fastapi import APIRouter, HTTPException, UploadFile, File
from pydantic import BaseModel

from app.models.profile import LinkedInProfile, OptimizationResult, ProfileScore, JobMatchResult
from app.agents.orchestrator import run_optimization
from app.agents.analyzer import analyze_profile
from app.services.job_matcher import match_job
from app.services.pdf_parser import parse_linkedin_pdf

router = APIRouter(prefix="/api", tags=["optimization"])


class OptimizeRequest(BaseModel):
    """Request body for profile optimization."""

    profile: LinkedInProfile
    job_description: str | None = None


class JobMatchRequest(BaseModel):
    """Request body for job matching."""

    profile: LinkedInProfile
    job_description: str


@router.post("/optimize", response_model=OptimizationResult)
async def optimize_profile(request: OptimizeRequest):
    """
    Run the full multi-agent optimization pipeline on a LinkedIn profile.
    
    Optionally include a job description for targeted keyword optimization.
    """
    try:
        # If a job description is provided, run job matching first
        job_match_result = None
        if request.job_description:
            job_match_result = await match_job(
                request.profile, request.job_description
            )

        # Run the full optimization pipeline
        result = await run_optimization(
            profile=request.profile,
            job_match=job_match_result,
        )
        return result
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Optimization failed: {str(e)}",
        )


@router.post("/analyze", response_model=ProfileScore)
async def analyze_profile_only(profile: LinkedInProfile):
    """
    Quick profile analysis — returns scores and feedback without optimization.
    """
    try:
        score = await analyze_profile(profile)
        return score
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Analysis failed: {str(e)}",
        )


@router.post("/match-job", response_model=JobMatchResult)
async def match_job_description(request: JobMatchRequest):
    """
    Compare a profile against a job description and identify keyword gaps.
    """
    try:
        result = await match_job(request.profile, request.job_description)
        return result
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Job matching failed: {str(e)}",
        )


@router.post("/upload-pdf")
async def upload_pdf(file: UploadFile = File(...)):
    """
    Upload a LinkedIn PDF export and extract profile data.
    
    Returns the parsed profile fields so the frontend can auto-fill the form.
    """
    if not file.filename or not file.filename.lower().endswith(".pdf"):
        raise HTTPException(
            status_code=400,
            detail="Please upload a PDF file (.pdf)",
        )
    
    try:
        pdf_bytes = await file.read()
        
        if len(pdf_bytes) > 10 * 1024 * 1024:  # 10 MB limit
            raise HTTPException(
                status_code=400,
                detail="PDF file is too large. Maximum size is 10 MB.",
            )
        
        profile = parse_linkedin_pdf(pdf_bytes)
        
        return {
            "success": True,
            "profile": profile.model_dump(),
            "message": f"Successfully extracted profile data from {file.filename}",
        }
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Failed to parse PDF: {str(e)}",
        )


@router.get("/health")
async def health_check():
    """Health check endpoint."""
    return {"status": "healthy", "service": "LinkedIn Profile Optimizer"}
