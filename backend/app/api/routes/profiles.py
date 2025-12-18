"""
API routes for profile generation and management.
"""

import logging
import uuid
import os
from typing import List
from pathlib import Path
from fastapi import APIRouter, Depends, HTTPException, BackgroundTasks, UploadFile, File
from fastapi.responses import JSONResponse
from sqlalchemy.orm import Session

from app.api.deps import get_database
from app.models import StudentProfile, TestRun, TestDimension
from app.schemas import (
    ProfileGenerationRequest,
    ProfileGenerationResponse,
    StudentProfileResponse,
    StudentProfileCreate
)
from app.services.genai_service import genai_service
from app.services.file_upload_service import file_upload_service
from app.database import Base, engine

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/profiles", tags=["profiles"])

# Upload directory
UPLOAD_DIR = Path(__file__).parent.parent.parent / "uploads"
UPLOAD_DIR.mkdir(exist_ok=True)


@router.post("/generate", response_model=ProfileGenerationResponse)
async def generate_profiles(
    request: ProfileGenerationRequest,
    background_tasks: BackgroundTasks,
    db: Session = Depends(get_database)
):
    """
    Generate synthetic student profiles using GenAI.
    """
    try:
        test_run_id = f"TEST_{uuid.uuid4().hex[:8]}"
        
        # Create test run record
        test_run = TestRun(
            test_run_id=test_run_id,
            profile_count=request.count,
            dimensions_tested=[d.value for d in request.dimensions],
            status="generating",
            progress_percentage=0.0
        )
        db.add(test_run)
        db.commit()
        
        # Generate profiles in background
        async def generate_task():
            try:
                profiles_data = await genai_service.generate_profiles(
                    count=request.count,
                    dimensions=[d.value for d in request.dimensions],
                    batch_size=request.batch_size
                )
                
                # Save profiles to database
                for profile_data in profiles_data:
                    profile = StudentProfile(
                        profile_id=profile_data.get("profile_id"),
                        name=profile_data.get("name"),
                        postcode=profile_data.get("postcode"),
                        region=profile_data.get("region"),
                        state=profile_data.get("state"),
                        family_income=profile_data.get("family_income"),
                        cibil_score=profile_data.get("cibil_score"),
                        requested_loan_amount=profile_data.get("requested_loan_amount"),
                        gpa=profile_data.get("gpa"),
                        course=profile_data.get("course"),
                        educational_background=profile_data.get("educational_background"),
                        co_applicant=profile_data.get("co_applicant"),
                        employment_type=profile_data.get("employment_type"),
                        family_structure=profile_data.get("family_structure"),
                        test_dimension=TestDimension(profile_data.get("test_dimension", "geographic"))
                    )
                    db.add(profile)
                
                # Update test run
                test_run.total_profiles_generated = len(profiles_data)
                test_run.status = "completed"
                test_run.progress_percentage = 100.0
                db.commit()
                
                logger.info(f"Generated {len(profiles_data)} profiles for test_run_id: {test_run_id}")
                
            except Exception as e:
                logger.error(f"Error generating profiles: {e}", exc_info=True)
                test_run.status = "failed"
                test_run.error_message = str(e)
                db.commit()
        
        # Start background task
        background_tasks.add_task(generate_task)
        
        return ProfileGenerationResponse(
            test_run_id=test_run_id,
            total_generated=0,
            profiles=[],
            status="generating",
            progress_percentage=0.0
        )
        
    except Exception as e:
        logger.error(f"Error in generate_profiles: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/", response_model=List[StudentProfileResponse])
async def list_profiles(
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_database)
):
    """
    List all student profiles.
    """
    try:
        profiles = db.query(StudentProfile).offset(skip).limit(limit).all()
        return profiles
    except Exception as e:
        logger.error(f"Error listing profiles: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/{profile_id}", response_model=StudentProfileResponse)
async def get_profile(
    profile_id: int,
    db: Session = Depends(get_database)
):
    """
    Get a specific student profile.
    """
    try:
        profile = db.query(StudentProfile).filter(StudentProfile.id == profile_id).first()
        if not profile:
            raise HTTPException(status_code=404, detail="Profile not found")
        return profile
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error getting profile: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/upload")
async def upload_file(
    file: UploadFile = File(...),
    background_tasks: BackgroundTasks = BackgroundTasks()
):
    """
    Upload a ZIP file containing student profile data.
    Supports Prolog database format (.pl files).
    """
    try:
        # Validate file type
        if not file.filename.endswith(".zip"):
            raise HTTPException(
                status_code=400,
                detail="Only ZIP files are supported"
            )
        
        # Generate job ID
        job_id = f"upload_{uuid.uuid4().hex[:12]}"
        
        # Save uploaded file
        file_path = UPLOAD_DIR / f"{job_id}_{file.filename}"
        with open(file_path, "wb") as f:
            content = await file.read()
            f.write(content)
        
        logger.info(f"File uploaded: {file.filename}, size: {len(content)} bytes")
        
        # Process in background
        def process_task():
            try:
                file_upload_service.process_upload(file_path, job_id)
            except Exception as e:
                logger.error(f"Error in background processing: {e}", exc_info=True)
                file_upload_service.processing_jobs[job_id] = {
                    "status": "failed",
                    "error": str(e)
                }
            finally:
                # Cleanup uploaded file after processing
                if file_path.exists():
                    file_path.unlink()
        
        if background_tasks:
            background_tasks.add_task(process_task)
        else:
            # If no background tasks, process synchronously (for testing)
            process_task()
        
        return JSONResponse({
            "job_id": job_id,
            "status": "uploaded",
            "message": "File uploaded successfully. Processing in background."
        })
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error uploading file: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=f"Failed to upload file: {str(e)}")


@router.get("/upload/status/{job_id}")
async def get_upload_status(job_id: str):
    """
    Get the status of a file upload/processing job.
    """
    status = file_upload_service.get_job_status(job_id)
    
    if not status:
        raise HTTPException(status_code=404, detail="Job not found")
    
    return JSONResponse({
        "job_id": job_id,
        "status": status.get("status", "unknown"),
        "progress": status.get("progress", 0),
        "imported": status.get("imported", 0),
        "total": status.get("total", 0),
        "error": status.get("error")
    })







