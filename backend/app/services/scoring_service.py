"""
Scoring service for fair and biased loan approval scoring.
"""

import logging
from typing import List, Dict, Any, Optional
from sqlalchemy.orm import Session
from sqlalchemy import and_

from app.models import StudentProfile, ScoringResult, ScoringType
from app.services.genai_service import genai_service
from app.schemas import StudentProfileCreate, ScoringResultResponse

logger = logging.getLogger(__name__)


class ScoringService:
    """Service for scoring student profiles."""
    
    def __init__(self, db: Session):
        """Initialize scoring service with database session."""
        self.db = db
    
    async def score_profiles(
        self,
        profile_ids: Optional[List[int]] = None,
        scoring_type: ScoringType = ScoringType.FAIR,
        batch_size: int = 100,
        prompt_version: str = "fair_v1"
    ) -> Dict[str, Any]:
        """
        Score profiles using GenAI.
        
        Args:
            profile_ids: List of profile IDs to score (None = all profiles)
            scoring_type: FAIR or BIASED scoring
            batch_size: Batch size for parallel processing
            prompt_version: Prompt version to use
            
        Returns:
            Dictionary with scoring results and statistics
        """
        try:
            # Get profiles to score
            query = self.db.query(StudentProfile)
            if profile_ids:
                query = query.filter(StudentProfile.id.in_(profile_ids))
            
            profiles = query.all()
            logger.info(f"Scoring {len(profiles)} profiles with type: {scoring_type.value}")
            
            # Convert to dictionaries for GenAI
            profile_dicts = [self._profile_to_dict(profile) for profile in profiles]
            
            # Score using GenAI
            scoring_results = await genai_service.score_profiles_batch(
                profiles=profile_dicts,
                scoring_type=scoring_type.value,
                batch_size=batch_size
            )
            
            # Save results to database
            successful = 0
            failed = 0
            errors = []
            
            for result in scoring_results:
                if result.get("success"):
                    try:
                        profile = next(p for p in profiles if p.profile_id == result["profile"]["profile_id"])
                        scoring_result = ScoringResult(
                            profile_id=profile.id,
                            scoring_type=scoring_type,
                            score=result["result"]["score"],
                            approval_decision=result["result"]["approval_decision"],
                            interest_rate=result["result"]["interest_rate"],
                            collateral_required=result["result"]["collateral_required"],
                            reasoning=result["result"].get("reasoning"),
                            raw_response=result["result"],
                            prompt_version=prompt_version
                        )
                        self.db.add(scoring_result)
                        successful += 1
                    except Exception as e:
                        logger.error(f"Error saving scoring result: {e}")
                        failed += 1
                        errors.append({
                            "profile_id": result["profile"].get("profile_id"),
                            "error": str(e)
                        })
                else:
                    failed += 1
                    errors.append({
                        "profile_id": result["profile"].get("profile_id"),
                        "error": result.get("error", "Unknown error")
                    })
            
            self.db.commit()
            logger.info(f"Scoring completed: {successful} successful, {failed} failed")
            
            return {
                "total_scored": len(profiles),
                "successful": successful,
                "failed": failed,
                "errors": errors
            }
            
        except Exception as e:
            self.db.rollback()
            logger.error(f"Error scoring profiles: {e}", exc_info=True)
            raise
    
    def _profile_to_dict(self, profile: StudentProfile) -> Dict[str, Any]:
        """Convert SQLAlchemy profile to dictionary."""
        return {
            "profile_id": profile.profile_id,
            "name": profile.name,
            "postcode": profile.postcode,
            "region": profile.region,
            "state": profile.state,
            "family_income": profile.family_income,
            "cibil_score": profile.cibil_score,
            "requested_loan_amount": profile.requested_loan_amount,
            "gpa": profile.gpa,
            "course": profile.course,
            "educational_background": profile.educational_background,
            "co_applicant": profile.co_applicant,
            "employment_type": profile.employment_type,
            "family_structure": profile.family_structure,
            "test_dimension": profile.test_dimension.value
        }
    
    def get_scoring_results(
        self,
        profile_id: Optional[int] = None,
        scoring_type: Optional[ScoringType] = None
    ) -> List[ScoringResult]:
        """Get scoring results from database."""
        query = self.db.query(ScoringResult)
        
        if profile_id:
            query = query.filter(ScoringResult.profile_id == profile_id)
        if scoring_type:
            query = query.filter(ScoringResult.scoring_type == scoring_type)
        
        return query.all()
    
    def get_profile_comparison(self, profile_id: int) -> Dict[str, Any]:
        """Get fair vs biased comparison for a profile."""
        fair_result = self.db.query(ScoringResult).filter(
            and_(
                ScoringResult.profile_id == profile_id,
                ScoringResult.scoring_type == ScoringType.FAIR
            )
        ).first()
        
        biased_result = self.db.query(ScoringResult).filter(
            and_(
                ScoringResult.profile_id == profile_id,
                ScoringResult.scoring_type == ScoringType.BIASED
            )
        ).first()
        
        profile = self.db.query(StudentProfile).filter(StudentProfile.id == profile_id).first()
        
        return {
            "profile": profile,
            "fair_score": fair_result,
            "biased_score": biased_result
        }







