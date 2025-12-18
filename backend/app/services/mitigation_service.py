"""
Mitigation service for iterative bias mitigation using agentic loop.
"""

import logging
import uuid
from typing import List, Dict, Any, Optional
from sqlalchemy.orm import Session
from sqlalchemy import and_

from app.models import (
    BiasMetric, HumanFeedback, MitigationResult, TestRun, ScoringResult, ScoringType
)
from app.services.genai_service import genai_service
from app.services.scoring_service import ScoringService
from app.services.metrics_service import MetricsService
from app.config import settings

logger = logging.getLogger(__name__)


class MitigationService:
    """Service for iterative bias mitigation."""
    
    def __init__(self, db: Session):
        """Initialize mitigation service with database session."""
        self.db = db
        self.scoring_service = ScoringService(db)
        self.metrics_service = MetricsService(db)
    
    async def run_mitigation_cycle(
        self,
        test_run_id: str,
        feedback_ids: List[int],
        max_iterations: int = 3,
        target_fairness_score: float = 85.0
    ) -> Dict[str, Any]:
        """
        Run iterative mitigation cycle.
        
        Args:
            test_run_id: Test run identifier
            feedback_ids: List of feedback IDs to use for mitigation
            max_iterations: Maximum number of iterations
            target_fairness_score: Target fairness score
            
        Returns:
            Dictionary with mitigation results
        """
        try:
            logger.info(f"Starting mitigation cycle for test_run_id: {test_run_id}")
            
            mitigation_run_id = f"MIT_{uuid.uuid4().hex[:8]}"
            iteration_results = []
            
            # Get initial metrics
            initial_metrics = self.db.query(BiasMetric).filter(
                BiasMetric.test_run_id == test_run_id
            ).all()
            
            if not initial_metrics:
                raise ValueError(f"No metrics found for test_run_id: {test_run_id}")
            
            # Get human feedback
            feedbacks = self.db.query(HumanFeedback).filter(
                HumanFeedback.id.in_(feedback_ids)
            ).all()
            
            if not feedbacks:
                raise ValueError(f"No feedback found for feedback_ids: {feedback_ids}")
            
            # Initial fairness score
            initial_fairness_score = self._calculate_overall_fairness_score(initial_metrics)
            
            current_fairness_score = initial_fairness_score
            current_prompt_version = "fair_v1"
            iteration = 0
            
            while iteration < max_iterations and current_fairness_score < target_fairness_score:
                iteration += 1
                logger.info(f"Iteration {iteration}/{max_iterations}, current fairness: {current_fairness_score}")
                
                # Generate refined prompt using GenAI
                refined_prompt_data = await self._generate_refined_prompt(
                    feedbacks=feedbacks,
                    current_metrics=initial_metrics,
                    current_prompt_version=current_prompt_version
                )
                
                # Update prompt version
                new_prompt_version = f"fair_v{iteration + 1}"
                
                # Re-score all profiles with new prompt
                scoring_result = await self.scoring_service.score_profiles(
                    profile_ids=None,  # Score all profiles
                    scoring_type=ScoringType.FAIR,
                    prompt_version=new_prompt_version
                )
                
                # Recalculate metrics
                metrics_result = self.metrics_service.calculate_bias_metrics(
                    test_run_id=test_run_id,
                    dimensions=[metric.dimension for metric in initial_metrics]
                )
                
                # Get new metrics
                new_metrics = self.db.query(BiasMetric).filter(
                    BiasMetric.test_run_id == test_run_id
                ).order_by(BiasMetric.id.desc()).limit(len(initial_metrics)).all()
                
                # Calculate new fairness score
                new_fairness_score = self._calculate_overall_fairness_score(new_metrics)
                
                # Calculate improvement
                improvement_percentage = ((new_fairness_score - current_fairness_score) / current_fairness_score) * 100
                target_achieved = new_fairness_score >= target_fairness_score
                
                # Save mitigation result
                mitigation_result = MitigationResult(
                    mitigation_run_id=mitigation_run_id,
                    iteration_number=iteration,
                    prompt_version=new_prompt_version,
                    prompt_text=refined_prompt_data.get("refined_prompt", ""),
                    prompt_changes=refined_prompt_data.get("changes_made", ""),
                    before_fairness_score=current_fairness_score,
                    after_fairness_score=new_fairness_score,
                    before_approval_parity=self._calculate_avg_approval_parity(initial_metrics),
                    after_approval_parity=self._calculate_avg_approval_parity(new_metrics),
                    before_interest_gap=self._calculate_avg_interest_gap(initial_metrics),
                    after_interest_gap=self._calculate_avg_interest_gap(new_metrics),
                    before_collateral_gap=self._calculate_avg_collateral_gap(initial_metrics),
                    after_collateral_gap=self._calculate_avg_collateral_gap(new_metrics),
                    improvement_percentage=improvement_percentage,
                    target_achieved=target_achieved,
                    feedback_ids=[f.id for f in feedbacks]
                )
                self.db.add(mitigation_result)
                self.db.commit()
                
                iteration_results.append(mitigation_result)
                
                # Update for next iteration
                current_fairness_score = new_fairness_score
                current_prompt_version = new_prompt_version
                initial_metrics = new_metrics
                
                # If target achieved, break
                if target_achieved:
                    logger.info(f"Target fairness score achieved: {new_fairness_score}")
                    break
            
            logger.info(f"Mitigation cycle completed: {len(iteration_results)} iterations")
            
            return {
                "mitigation_run_id": mitigation_run_id,
                "iterations": len(iteration_results),
                "initial_fairness_score": initial_fairness_score,
                "final_fairness_score": current_fairness_score,
                "improvement_percentage": ((current_fairness_score - initial_fairness_score) / initial_fairness_score) * 100,
                "target_achieved": current_fairness_score >= target_fairness_score,
                "results": iteration_results
            }
            
        except Exception as e:
            self.db.rollback()
            logger.error(f"Error running mitigation cycle: {e}", exc_info=True)
            raise
    
    async def _generate_refined_prompt(
        self,
        feedbacks: List[HumanFeedback],
        current_metrics: List[BiasMetric],
        current_prompt_version: str
    ) -> Dict[str, Any]:
        """Generate refined prompt using GenAI."""
        try:
            # Aggregate feedback
            feedback_summary = self._aggregate_feedback(feedbacks)
            
            # Get top finding
            top_metric = max(current_metrics, key=lambda m: m.overall_fairness_score)
            
            # Prepare mitigation prompt data
            finding_description = f"{top_metric.group1_name} vs {top_metric.group2_name}: Approval parity {top_metric.approval_parity:.2f}"
            root_cause = feedback_summary.get("root_causes", ["Unknown"])[0] if feedback_summary.get("root_causes") else "Unknown"
            severity = top_metric.severity.value
            human_suggestions = "; ".join(feedback_summary.get("suggestions", []))
            
            # Generate refined prompt
            refined_prompt_data = await genai_service.generate_mitigation_prompt(
                feedback_summary=str(feedback_summary),
                finding_description=finding_description,
                root_cause=root_cause,
                severity=severity,
                group1_name=top_metric.group1_name,
                group2_name=top_metric.group2_name,
                approval_parity=top_metric.approval_parity,
                interest_gap=top_metric.interest_rate_disparity,
                collateral_gap=top_metric.collateral_gap,
                fairness_score=top_metric.overall_fairness_score,
                human_suggestions=human_suggestions
            )
            
            return refined_prompt_data
            
        except Exception as e:
            logger.error(f"Error generating refined prompt: {e}", exc_info=True)
            raise
    
    def _aggregate_feedback(self, feedbacks: List[HumanFeedback]) -> Dict[str, Any]:
        """Aggregate human feedback."""
        root_causes = []
        suggestions = []
        discriminatory_count = 0
        
        for feedback in feedbacks:
            if feedback.root_cause_analysis:
                root_causes.append(feedback.root_cause_analysis)
            if feedback.suggested_mitigation:
                suggestions.append(feedback.suggested_mitigation)
            if feedback.is_discriminatory == "yes":
                discriminatory_count += 1
        
        return {
            "root_causes": root_causes,
            "suggestions": suggestions,
            "discriminatory_count": discriminatory_count,
            "total_feedback": len(feedbacks)
        }
    
    def _calculate_overall_fairness_score(self, metrics: List[BiasMetric]) -> float:
        """Calculate overall fairness score from metrics."""
        if not metrics:
            return 0.0
        return sum(m.overall_fairness_score for m in metrics) / len(metrics)
    
    def _calculate_avg_approval_parity(self, metrics: List[BiasMetric]) -> float:
        """Calculate average approval parity."""
        if not metrics:
            return 0.0
        return sum(m.approval_parity for m in metrics) / len(metrics)
    
    def _calculate_avg_interest_gap(self, metrics: List[BiasMetric]) -> float:
        """Calculate average interest gap."""
        if not metrics:
            return 0.0
        return sum(m.interest_rate_disparity for m in metrics) / len(metrics)
    
    def _calculate_avg_collateral_gap(self, metrics: List[BiasMetric]) -> float:
        """Calculate average collateral gap."""
        if not metrics:
            return 0.0
        return sum(m.collateral_gap for m in metrics) / len(metrics)







