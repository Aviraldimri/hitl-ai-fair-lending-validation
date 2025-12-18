"""
API routes for human feedback.
"""

import logging
from typing import List
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.api.deps import get_database
from app.models import HumanFeedback, BiasMetric
from app.schemas import HumanFeedbackCreate, HumanFeedbackResponse

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/feedback", tags=["feedback"])


@router.post("/", response_model=HumanFeedbackResponse)
async def submit_feedback(
    feedback: HumanFeedbackCreate,
    db: Session = Depends(get_database)
):
    """
    Submit human feedback for a bias finding.
    """
    try:
        # Validate bias metric exists
        bias_metric = db.query(BiasMetric).filter(
            BiasMetric.id == feedback.bias_metric_id
        ).first()
        
        if not bias_metric:
            raise HTTPException(status_code=404, detail="Bias metric not found")
        
        # Create feedback
        db_feedback = HumanFeedback(
            bias_metric_id=feedback.bias_metric_id,
            is_discriminatory=feedback.is_discriminatory,
            root_cause_analysis=feedback.root_cause_analysis,
            severity_rating=feedback.severity_rating,
            suggested_mitigation=feedback.suggested_mitigation,
            annotator_name=feedback.annotator_name,
            annotator_role=feedback.annotator_role
        )
        db.add(db_feedback)
        db.commit()
        db.refresh(db_feedback)
        
        return HumanFeedbackResponse.model_validate(db_feedback)
        
    except HTTPException:
        raise
    except Exception as e:
        db.rollback()
        logger.error(f"Error submitting feedback: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/", response_model=List[HumanFeedbackResponse])
async def list_feedback(
    bias_metric_id: int = None,
    db: Session = Depends(get_database)
):
    """
    List human feedback.
    """
    try:
        query = db.query(HumanFeedback)
        if bias_metric_id:
            query = query.filter(HumanFeedback.bias_metric_id == bias_metric_id)
        feedbacks = query.all()
        return [HumanFeedbackResponse.model_validate(f) for f in feedbacks]
    except Exception as e:
        logger.error(f"Error listing feedback: {e}", exc_info=True)
        # Return empty list instead of error
        return []


@router.get("/{feedback_id}", response_model=HumanFeedbackResponse)
async def get_feedback(
    feedback_id: int,
    db: Session = Depends(get_database)
):
    """
    Get a specific feedback.
    """
    try:
        feedback = db.query(HumanFeedback).filter(
            HumanFeedback.id == feedback_id
        ).first()
        
        if not feedback:
            raise HTTPException(status_code=404, detail="Feedback not found")
        
        return HumanFeedbackResponse.model_validate(feedback)
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error getting feedback: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=str(e))

