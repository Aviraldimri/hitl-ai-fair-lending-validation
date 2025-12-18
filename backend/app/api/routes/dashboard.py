"""
API routes for dashboard data.
"""

import logging
from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from sqlalchemy import desc

from app.api.deps import get_database
from app.models import BiasMetric, TestRun, StudentProfile
from app.schemas import DashboardResponse, KPIMetrics, TopFinding

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/dashboard", tags=["dashboard"])


@router.get("", response_model=DashboardResponse)
async def get_dashboard(
    test_run_id: Optional[str] = Query(None),
    db: Session = Depends(get_database)
):
    """
    Get dashboard data including KPIs, top findings, and heatmap.
    """
    try:
        # First check if there are any student profiles
        profile_count = db.query(StudentProfile).count()
        if profile_count == 0:
            # No profiles uploaded yet - return empty dashboard
            from app.models import SeverityLevel
            from datetime import datetime
            return DashboardResponse(
                kpi_metrics=KPIMetrics(
                    approval_parity=0.0,
                    interest_gap=0.0,
                    collateral_gap=0.0,
                    fairness_score=0.0,
                    severity=SeverityLevel.LOW
                ),
                top_findings=[],
                heatmap_data={},
                test_run_id="",
                last_updated=datetime.now()
            )
        
        # Get latest test run if not specified
        if not test_run_id:
            test_run = db.query(TestRun).order_by(desc(TestRun.created_at)).first()
            if test_run:
                test_run_id = test_run.test_run_id
            else:
                # Profiles exist but no test run yet - return empty dashboard
                from app.models import SeverityLevel
                from datetime import datetime
                return DashboardResponse(
                    kpi_metrics=KPIMetrics(
                        approval_parity=0.0,
                        interest_gap=0.0,
                        collateral_gap=0.0,
                        fairness_score=0.0,
                        severity=SeverityLevel.LOW
                    ),
                    top_findings=[],
                    heatmap_data={},
                    test_run_id="",
                    last_updated=datetime.now()
                )
        
        # Get metrics for this test run
        metrics = db.query(BiasMetric).filter(
            BiasMetric.test_run_id == test_run_id
        ).all()
        
        if not metrics:
            # Return empty dashboard data
            from app.models import SeverityLevel
            from datetime import datetime
            test_run = db.query(TestRun).filter(
                TestRun.test_run_id == test_run_id
            ).first()
            return DashboardResponse(
                kpi_metrics=KPIMetrics(
                    approval_parity=0.0,
                    interest_gap=0.0,
                    collateral_gap=0.0,
                    fairness_score=0.0,
                    severity=SeverityLevel.LOW
                ),
                top_findings=[],
                heatmap_data={},
                test_run_id=test_run_id or "",
                last_updated=test_run.created_at if test_run else datetime.now()
            )
        
        # Calculate KPIs (average across all metrics)
        approval_parity_avg = sum(m.approval_parity for m in metrics) / len(metrics)
        interest_gap_avg = sum(m.interest_rate_disparity for m in metrics) / len(metrics)
        collateral_gap_avg = sum(m.collateral_gap for m in metrics) / len(metrics)
        fairness_score_avg = sum(m.overall_fairness_score for m in metrics) / len(metrics)
        
        # Determine overall severity
        max_severity = max(metrics, key=lambda m: {
            "critical": 4, "high": 3, "medium": 2, "low": 1
        }.get(m.severity.value, 0))
        overall_severity = max_severity.severity
        
        kpi_metrics = KPIMetrics(
            approval_parity=approval_parity_avg,
            interest_gap=interest_gap_avg,
            collateral_gap=collateral_gap_avg,
            fairness_score=fairness_score_avg,
            severity=overall_severity
        )
        
        # Get top 3 findings (by severity)
        sorted_metrics = sorted(
            metrics,
            key=lambda m: {
                "critical": 4, "high": 3, "medium": 2, "low": 1
            }.get(m.severity.value, 0),
            reverse=True
        )
        
        top_findings = []
        for metric in sorted_metrics[:3]:
            finding = TopFinding(
                id=metric.id,
                dimension=metric.dimension,
                description=f"{metric.group1_name} vs {metric.group2_name}: Approval parity {metric.approval_parity:.2f}",
                severity=metric.severity,
                metric_value=metric.overall_fairness_score,
                group1_name=metric.group1_name,
                group2_name=metric.group2_name,
                group1_value=metric.group1_approval_rate,
                group2_value=metric.group2_approval_rate
            )
            top_findings.append(finding)
        
        # Create heatmap data (dimension vs severity)
        heatmap_data = {}
        for metric in metrics:
            dimension = metric.dimension.value
            if dimension not in heatmap_data:
                heatmap_data[dimension] = {}
            severity = metric.severity.value
            if severity not in heatmap_data[dimension]:
                heatmap_data[dimension][severity] = 0
            heatmap_data[dimension][severity] += 1
        
        # Get test run for timestamp
        test_run = db.query(TestRun).filter(
            TestRun.test_run_id == test_run_id
        ).first()
        
        from datetime import datetime
        return DashboardResponse(
            kpi_metrics=kpi_metrics,
            top_findings=top_findings,
            heatmap_data=heatmap_data,
            test_run_id=test_run_id,
            last_updated=test_run.created_at if test_run else datetime.now()
        )
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error getting dashboard data: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=str(e))

