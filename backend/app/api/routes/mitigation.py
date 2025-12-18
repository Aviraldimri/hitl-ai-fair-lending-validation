"""
API routes for bias mitigation.
"""

import logging
from typing import List
from fastapi import APIRouter, Depends, HTTPException, BackgroundTasks
from sqlalchemy.orm import Session

from app.api.deps import get_database
from app.models import MitigationResult
from app.schemas import (
    MitigationRequest,
    MitigationComparisonResponse,
    MitigationResultResponse
)
from app.services.mitigation_service import MitigationService

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/mitigation", tags=["mitigation"])


@router.post("/run", response_model=MitigationComparisonResponse)
async def run_mitigation(
    request: MitigationRequest,
    background_tasks: BackgroundTasks,
    db: Session = Depends(get_database)
):
    """
    Run iterative mitigation cycle.
    """
    try:
        mitigation_service = MitigationService(db)
        
        # Run mitigation
        result = await mitigation_service.run_mitigation_cycle(
            test_run_id=request.test_run_id,
            feedback_ids=request.feedback_ids,
            max_iterations=request.max_iterations,
            target_fairness_score=request.target_fairness_score
        )
        
        # Get mitigation results
        mitigation_results = db.query(MitigationResult).filter(
            MitigationResult.mitigation_run_id == result["mitigation_run_id"]
        ).order_by(MitigationResult.iteration_number).all()
        
        return MitigationComparisonResponse(
            mitigation_run_id=result["mitigation_run_id"],
            iterations=[MitigationResultResponse.model_validate(r) for r in mitigation_results],
            initial_fairness_score=result["initial_fairness_score"],
            final_fairness_score=result["final_fairness_score"],
            total_improvement=result["improvement_percentage"],
            target_achieved=result["target_achieved"]
        )
        
    except Exception as e:
        logger.error(f"Error running mitigation: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/history/{mitigation_run_id}", response_model=MitigationComparisonResponse)
async def get_mitigation_history(
    mitigation_run_id: str,
    db: Session = Depends(get_database)
):
    """
    Get mitigation history for a run.
    """
    try:
        mitigation_results = db.query(MitigationResult).filter(
            MitigationResult.mitigation_run_id == mitigation_run_id
        ).order_by(MitigationResult.iteration_number).all()
        
        if not mitigation_results:
            raise HTTPException(status_code=404, detail="Mitigation run not found")
        
        initial_result = mitigation_results[0]
        final_result = mitigation_results[-1]
        
        return MitigationComparisonResponse(
            mitigation_run_id=mitigation_run_id,
            iterations=[MitigationResultResponse.model_validate(r) for r in mitigation_results],
            initial_fairness_score=initial_result.before_fairness_score or 0.0,
            final_fairness_score=final_result.after_fairness_score,
            total_improvement=final_result.improvement_percentage,
            target_achieved=final_result.target_achieved
        )
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error getting mitigation history: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/", response_model=List[MitigationResultResponse])
async def list_mitigations(
    db: Session = Depends(get_database)
):
    """
    List all mitigation results.
    """
    try:
        mitigations = db.query(MitigationResult).all()
        return [MitigationResultResponse.model_validate(m) for m in mitigations]
    except Exception as e:
        logger.error(f"Error listing mitigations: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=str(e))







