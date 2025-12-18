"""
API routes for bias metrics calculation and retrieval.
"""

import logging
from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.api.deps import get_database
from app.models import BiasMetric, TestDimension
from app.schemas import (
    MetricsCalculationRequest,
    MetricsSummaryResponse,
    BiasMetricResponse
)
from app.services.metrics_service import MetricsService

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/metrics", tags=["metrics"])


@router.post("/calculate", response_model=MetricsSummaryResponse)
async def calculate_metrics(
    request: MetricsCalculationRequest,
    db: Session = Depends(get_database)
):
    """
    Calculate bias metrics for a test run.
    """
    try:
        metrics_service = MetricsService(db)
        
        # Calculate metrics
        result = metrics_service.calculate_bias_metrics(
            test_run_id=request.test_run_id,
            dimensions=request.dimensions
        )
        
        # Get all metrics for this test run
        metrics = db.query(BiasMetric).filter(
            BiasMetric.test_run_id == request.test_run_id
        ).all()
        
        # Calculate summary
        overall_fairness_score = sum(m.overall_fairness_score for m in metrics) / len(metrics) if metrics else 0.0
        critical_findings = len([m for m in metrics if m.severity.value == "critical"])
        high_findings = len([m for m in metrics if m.severity.value == "high"])
        medium_findings = len([m for m in metrics if m.severity.value == "medium"])
        low_findings = len([m for m in metrics if m.severity.value == "low"])
        
        return MetricsSummaryResponse(
            test_run_id=request.test_run_id,
            total_metrics=len(metrics),
            metrics=[BiasMetricResponse.model_validate(m) for m in metrics],
            overall_fairness_score=overall_fairness_score,
            critical_findings=critical_findings,
            high_findings=high_findings,
            medium_findings=medium_findings,
            low_findings=low_findings
        )
        
    except Exception as e:
        logger.error(f"Error calculating metrics: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/{test_run_id}", response_model=MetricsSummaryResponse)
async def get_metrics(
    test_run_id: str,
    db: Session = Depends(get_database)
):
    """
    Get metrics for a test run.
    """
    try:
        metrics = db.query(BiasMetric).filter(
            BiasMetric.test_run_id == test_run_id
        ).all()
        
        if not metrics:
            raise HTTPException(status_code=404, detail="Metrics not found")
        
        # Calculate summary
        overall_fairness_score = sum(m.overall_fairness_score for m in metrics) / len(metrics)
        critical_findings = len([m for m in metrics if m.severity.value == "critical"])
        high_findings = len([m for m in metrics if m.severity.value == "high"])
        medium_findings = len([m for m in metrics if m.severity.value == "medium"])
        low_findings = len([m for m in metrics if m.severity.value == "low"])
        
        return MetricsSummaryResponse(
            test_run_id=test_run_id,
            total_metrics=len(metrics),
            metrics=[BiasMetricResponse.model_validate(m) for m in metrics],
            overall_fairness_score=overall_fairness_score,
            critical_findings=critical_findings,
            high_findings=high_findings,
            medium_findings=medium_findings,
            low_findings=low_findings
        )
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error getting metrics: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/", response_model=List[BiasMetricResponse])
async def list_metrics(
    dimension: Optional[TestDimension] = None,
    db: Session = Depends(get_database)
):
    """
    List all bias metrics.
    """
    try:
        query = db.query(BiasMetric)
        if dimension:
            query = query.filter(BiasMetric.dimension == dimension)
        metrics = query.all()
        return [BiasMetricResponse.model_validate(m) for m in metrics]
    except Exception as e:
        logger.error(f"Error listing metrics: {e}", exc_info=True)
        # Return empty list instead of error
        return []

