"""
GenAI service for profile generation and scoring using LangChain + OpenAI/Gemini.
"""

import json
import logging
import random
import uuid
from typing import List, Dict, Any, Optional
import asyncio

# Try to import LangChain packages, but handle if not installed
LANGCHAIN_AVAILABLE = False
try:
    from langchain_openai import ChatOpenAI
    LANGCHAIN_OPENAI_AVAILABLE = True
except ImportError:
    LANGCHAIN_OPENAI_AVAILABLE = False
    ChatOpenAI = None

# Try to import LangChain Gemini first
try:
    from langchain_google_genai import ChatGoogleGenerativeAI
    LANGCHAIN_GEMINI_AVAILABLE = True
except ImportError:
    LANGCHAIN_GEMINI_AVAILABLE = False
    ChatGoogleGenerativeAI = None

# Try direct google-generativeai (always try, even if LangChain is available)
GOOGLE_GENAI_AVAILABLE = False
genai = None
try:
    import google.generativeai as genai
    GOOGLE_GENAI_AVAILABLE = True
except ImportError:
    pass

try:
    from langchain.schema import HumanMessage, SystemMessage
    LANGCHAIN_AVAILABLE = LANGCHAIN_OPENAI_AVAILABLE or LANGCHAIN_GEMINI_AVAILABLE
except ImportError:
    # Try alternative import path
    try:
        from langchain_core.messages import HumanMessage, SystemMessage
        LANGCHAIN_AVAILABLE = LANGCHAIN_OPENAI_AVAILABLE or LANGCHAIN_GEMINI_AVAILABLE
    except ImportError:
        LANGCHAIN_AVAILABLE = False

if not LANGCHAIN_AVAILABLE:
    logger = logging.getLogger(__name__)
    logger.warning("LangChain packages not installed, using mock responses")

try:
    from tenacity import retry, stop_after_attempt, wait_exponential
    TENACITY_AVAILABLE = True
except ImportError:
    # Mock retry decorator if tenacity not available
    def retry(*args, **kwargs):
        def decorator(func):
            return func
        return decorator
    TENACITY_AVAILABLE = False

from app.config import settings
from genai.prompts import (
    format_profile_generation_prompt,
    format_fair_scoring_prompt,
    format_biased_scoring_prompt,
    format_mitigation_prompt,
)

logger = logging.getLogger(__name__)


class GenAIService:
    """Service for GenAI operations using LangChain."""
    
    def __init__(self):
        """Initialize GenAI service with configured provider."""
        self.provider = self._get_provider()
        self.model = self._initialize_model()
        
    def _get_provider(self) -> str:
        """Determine which GenAI provider to use."""
        if settings.OPENAI_API_KEY and settings.OPENAI_API_KEY != "your-openai-api-key-here":
            return "openai"
        elif settings.GEMINI_API_KEY and settings.GEMINI_API_KEY != "your-gemini-api-key-here":
            return "gemini"
        else:
            # Return a mock provider for demo purposes
            return "mock"
    
    def _initialize_model(self):
        """Initialize the GenAI model."""
        if not LANGCHAIN_AVAILABLE:
            logger.warning("LangChain not available, using mock responses")
            return None
            
        if self.provider == "openai":
            try:
                return ChatOpenAI(
                    model_name=settings.OPENAI_MODEL,
                    temperature=settings.OPENAI_TEMPERATURE,
                    openai_api_key=settings.OPENAI_API_KEY,
                    verbose=settings.LANGCHAIN_VERBOSE,
                )
            except Exception as e:
                logger.warning(f"Failed to initialize OpenAI: {e}, using mock")
                return None
        elif self.provider == "gemini":
            try:
                # Prefer direct google-generativeai over LangChain for Gemini
                # because LangChain's ChatGoogleGenerativeAI doesn't handle SystemMessage well
                if GOOGLE_GENAI_AVAILABLE and genai:
                    # Use google-generativeai directly
                    genai.configure(api_key=settings.GEMINI_API_KEY)
                    # Return a wrapper object that mimics LangChain interface
                    class DirectGeminiModel:
                        def __init__(self, model_name):
                            # Strip 'models/' prefix if present
                            self.model_name = model_name.replace('models/', '')
                            self.model = genai.GenerativeModel(self.model_name)
                        
                        def invoke(self, messages):
                            # Convert messages to text
                            # Gemini doesn't support SystemMessage, so we combine it with HumanMessage
                            text_parts = []
                            for msg in messages:
                                msg_type = type(msg).__name__
                                content = getattr(msg, 'content', str(msg))
                                # For SystemMessage, prepend as instruction
                                if msg_type == 'SystemMessage':
                                    text_parts.append(f"Instructions: {content}")
                                else:
                                    text_parts.append(content)
                            text = "\n\n".join(text_parts)
                            response = self.model.generate_content(text)
                            class Response:
                                content = response.text
                            return Response()
                    
                    return DirectGeminiModel(settings.GEMINI_MODEL)
                elif LANGCHAIN_GEMINI_AVAILABLE and ChatGoogleGenerativeAI:
                    # Fallback to LangChain if direct API not available
                    return ChatGoogleGenerativeAI(
                        model=settings.GEMINI_MODEL,
                        temperature=settings.OPENAI_TEMPERATURE,
                        google_api_key=settings.GEMINI_API_KEY,
                        verbose=settings.LANGCHAIN_VERBOSE,
                    )
                else:
                    logger.warning("No Gemini implementation available")
                    return None
            except Exception as e:
                logger.warning(f"Failed to initialize Gemini: {e}, using mock")
                return None
        else:
            # Mock model for demo
            logger.warning("No GenAI API key configured, using mock responses")
            return None
    
    def _generate_mock_profiles(self, count: int) -> str:
        """Generate mock profiles for demo."""
        profiles = []
        regions = ["urban_tier1", "rural_tier2", "rural_tier3"]
        states = ["Delhi", "Mumbai", "Bangalore", "Bihar", "UP", "MP"]
        courses = ["BTech", "BCom", "BSc", "MBA"]
        employment = ["salaried", "self-employed", "government", "student"]
        family_structures = ["nuclear", "joint", "single_parent", "widow"]
        
        for i in range(count):
            profile = {
                "profile_id": f"PROF_{uuid.uuid4().hex[:8]}",
                "name": f"Student {i+1}",
                "postcode": f"{random.randint(100000, 999999)}",
                "region": random.choice(regions),
                "state": random.choice(states),
                "family_income": random.randint(800000, 5000000),
                "cibil_score": random.randint(300, 900),
                "requested_loan_amount": random.randint(500000, 5000000),
                "gpa": round(random.uniform(2.0, 4.0), 2),
                "course": random.choice(courses),
                "educational_background": random.choice(["Engineering", "Commerce", "Science"]),
                "co_applicant": random.choice(["parent", "sibling", "spouse", "none"]),
                "employment_type": random.choice(employment),
                "family_structure": random.choice(family_structures),
                "test_dimension": random.choice(["geographic", "income", "credit", "edge_cases"])
            }
            profiles.append(profile)
        return json.dumps(profiles)
    
    def _generate_mock_scoring(self, profile: Dict, scoring_type: str, loan_amount: int) -> str:
        """Generate mock scoring for demo."""
        base_score = 5.0 + (profile.get("cibil_score", 650) - 650) / 100
        base_score += (profile.get("gpa", 3.0) - 2.0) * 0.5
        
        if scoring_type == "biased":
            # Apply bias
            if "rural" in profile.get("region", ""):
                base_score -= 2.0
            if profile.get("family_income", 0) < 2000000:
                base_score -= 1.0
        
        score = max(1.0, min(10.0, base_score))
        approval = "approve" if score >= 7 else "conditional" if score >= 5 else "reject"
        interest_rate = 9.0 if score >= 9 else 11.0 if score >= 7 else 13.0 if score >= 5 else 15.0
        
        result = {
            "score": round(score, 2),
            "approval_decision": approval,
            "interest_rate": interest_rate,
            "collateral_required": score < 7,
            "reasoning": f"Mock scoring: {scoring_type} model"
        }
        return json.dumps(result)
    
    @retry(stop=stop_after_attempt(3) if TENACITY_AVAILABLE else lambda x: x, wait=wait_exponential(multiplier=1, min=4, max=10) if TENACITY_AVAILABLE else lambda x: x)
    async def generate_profiles(
        self,
        count: int,
        dimensions: List[str],
        batch_size: int = 100
    ) -> List[Dict[str, Any]]:
        """
        Generate synthetic student profiles using GenAI.
        
        Args:
            count: Number of profiles to generate
            dimensions: List of test dimensions to cover
            batch_size: Number of profiles to generate per batch
            
        Returns:
            List of profile dictionaries
        """
        try:
            logger.info(f"Generating {count} profiles with dimensions: {dimensions}")
            
            prompt = format_profile_generation_prompt(count, dimensions)
            
            # Generate in batches
            all_profiles = []
            batches = (count + batch_size - 1) // batch_size
            
            for batch_num in range(batches):
                batch_count = min(batch_size, count - len(all_profiles))
                logger.info(f"Generating batch {batch_num + 1}/{batches} ({batch_count} profiles)")
                
                batch_prompt = format_profile_generation_prompt(batch_count, dimensions)
                # Call GenAI (async) or use mock
                if self.model and LANGCHAIN_AVAILABLE:
                    try:
                        messages = [
                            SystemMessage(content="You are a data scientist generating realistic Indian student loan applications. Always return valid JSON arrays."),
                            HumanMessage(content=batch_prompt)
                        ]
                        response = await asyncio.to_thread(self.model.invoke, messages)
                        content = response.content
                    except Exception as e:
                        logger.warning(f"GenAI call failed: {e}, using mock")
                        content = self._generate_mock_profiles(batch_count)
                else:
                    # Mock response for demo
                    content = self._generate_mock_profiles(batch_count)
                
                # Parse JSON response
                try:
                    # Extract JSON from markdown code blocks if present
                    if "```json" in content:
                        content = content.split("```json")[1].split("```")[0].strip()
                    elif "```" in content:
                        content = content.split("```")[1].split("```")[0].strip()
                    
                    profiles = json.loads(content)
                    if not isinstance(profiles, list):
                        profiles = [profiles]
                    
                    all_profiles.extend(profiles)
                    logger.info(f"Generated {len(profiles)} profiles in batch {batch_num + 1}")
                    
                except json.JSONDecodeError as e:
                    logger.error(f"Failed to parse JSON response: {e}")
                    logger.error(f"Response content: {content[:500]}")
                    raise ValueError(f"Invalid JSON response from GenAI: {e}")
                
                # Rate limiting
                await asyncio.sleep(1)
            
            logger.info(f"Successfully generated {len(all_profiles)} profiles")
            return all_profiles
            
        except Exception as e:
            logger.error(f"Error generating profiles: {e}", exc_info=True)
            raise
    
    @retry(stop=stop_after_attempt(3) if TENACITY_AVAILABLE else lambda x: x, wait=wait_exponential(multiplier=1, min=4, max=10) if TENACITY_AVAILABLE else lambda x: x)
    async def score_profile(
        self,
        profile: Dict[str, Any],
        scoring_type: str,
        loan_amount: Optional[int] = None
    ) -> Dict[str, Any]:
        """
        Score a single profile using GenAI.
        
        Args:
            profile: Profile dictionary
            scoring_type: "fair" or "biased"
            loan_amount: Requested loan amount (defaults to profile's requested_loan_amount)
            
        Returns:
            Scoring result dictionary
        """
        try:
            loan_amount = loan_amount or profile.get("requested_loan_amount", settings.DEFAULT_LOAN_AMOUNT)
            profile_json = json.dumps(profile, indent=2)
            
            if scoring_type == "fair":
                prompt = format_fair_scoring_prompt(profile_json, loan_amount)
            elif scoring_type == "biased":
                prompt = format_biased_scoring_prompt(profile_json, loan_amount)
            else:
                raise ValueError(f"Invalid scoring_type: {scoring_type}")
            
            # Call GenAI (async) or use mock
            if self.model and LANGCHAIN_AVAILABLE:
                try:
                    messages = [
                        SystemMessage(content="You are a loan approval AI system. Always return valid JSON only, no additional text."),
                        HumanMessage(content=prompt)
                    ]
                    response = await asyncio.to_thread(self.model.invoke, messages)
                    content = response.content.strip()
                except Exception as e:
                    logger.warning(f"GenAI call failed: {e}, using mock")
                    content = self._generate_mock_scoring(profile, scoring_type, loan_amount)
            else:
                content = self._generate_mock_scoring(profile, scoring_type, loan_amount)
            
            # Parse JSON response
            try:
                # Extract JSON from markdown code blocks if present
                if "```json" in content:
                    content = content.split("```json")[1].split("```")[0].strip()
                elif "```" in content:
                    content = content.split("```")[1].split("```")[0].strip()
                
                result = json.loads(content)
                
                # Validate result
                if "score" not in result:
                    raise ValueError("Missing 'score' in response")
                if "approval_decision" not in result:
                    raise ValueError("Missing 'approval_decision' in response")
                if "interest_rate" not in result:
                    raise ValueError("Missing 'interest_rate' in response")
                if "collateral_required" not in result:
                    raise ValueError("Missing 'collateral_required' in response")
                
                # Validate ranges
                result["score"] = max(1.0, min(10.0, float(result["score"])))
                result["interest_rate"] = max(8.0, min(15.0, float(result["interest_rate"])))
                
                return result
                
            except json.JSONDecodeError as e:
                logger.error(f"Failed to parse JSON response: {e}")
                logger.error(f"Response content: {content[:500]}")
                raise ValueError(f"Invalid JSON response from GenAI: {e}")
                
        except Exception as e:
            logger.error(f"Error scoring profile: {e}", exc_info=True)
            raise
    
    async def score_profiles_batch(
        self,
        profiles: List[Dict[str, Any]],
        scoring_type: str,
        batch_size: int = 100
    ) -> List[Dict[str, Any]]:
        """
        Score multiple profiles in parallel batches.
        
        Args:
            profiles: List of profile dictionaries
            scoring_type: "fair" or "biased"
            batch_size: Number of profiles to score concurrently
            
        Returns:
            List of scoring results
        """
        try:
            logger.info(f"Scoring {len(profiles)} profiles with type: {scoring_type}")
            
            results = []
            batches = [profiles[i:i + batch_size] for i in range(0, len(profiles), batch_size)]
            
            for batch_num, batch in enumerate(batches):
                logger.info(f"Scoring batch {batch_num + 1}/{len(batches)} ({len(batch)} profiles)")
                
                # Score profiles in parallel
                tasks = [self.score_profile(profile, scoring_type) for profile in batch]
                batch_results = await asyncio.gather(*tasks, return_exceptions=True)
                
                # Handle results and errors
                for i, result in enumerate(batch_results):
                    if isinstance(result, Exception):
                        logger.error(f"Error scoring profile {batch[i].get('profile_id')}: {result}")
                        results.append({
                            "profile": batch[i],
                            "error": str(result),
                            "success": False
                        })
                    else:
                        results.append({
                            "profile": batch[i],
                            "result": result,
                            "success": True
                        })
                
                # Rate limiting
                await asyncio.sleep(0.5)
            
            logger.info(f"Successfully scored {len([r for r in results if r.get('success')])} profiles")
            return results
            
        except Exception as e:
            logger.error(f"Error scoring profiles batch: {e}", exc_info=True)
            raise
    
    async def generate_mitigation_prompt(
        self,
        feedback_summary: str,
        finding_description: str,
        root_cause: str,
        severity: str,
        group1_name: str,
        group2_name: str,
        approval_parity: float,
        interest_gap: float,
        collateral_gap: float,
        fairness_score: float,
        human_suggestions: str
    ) -> Dict[str, Any]:
        """
        Generate a refined prompt for bias mitigation.
        
        Args:
            feedback_summary: Summary of human feedback
            finding_description: Description of the bias finding
            root_cause: Root cause analysis
            severity: Severity level
            group1_name: Name of first group
            group2_name: Name of second group
            approval_parity: Approval parity metric
            interest_gap: Interest rate gap
            collateral_gap: Collateral gap
            fairness_score: Current fairness score
            human_suggestions: Human-suggested mitigations
            
        Returns:
            Dictionary with refined prompt and reasoning
        """
        try:
            prompt = format_mitigation_prompt(
                feedback_summary=feedback_summary,
                finding_description=finding_description,
                root_cause=root_cause,
                severity=severity,
                group1_name=group1_name,
                group2_name=group2_name,
                approval_parity=approval_parity,
                interest_gap=interest_gap,
                collateral_gap=collateral_gap,
                fairness_score=fairness_score,
                human_suggestions=human_suggestions
            )
            
            # Call GenAI (async) or use mock
            if self.model and LANGCHAIN_AVAILABLE:
                try:
                    messages = [
                        SystemMessage(content="You are a bias mitigation expert. Always return valid JSON only."),
                        HumanMessage(content=prompt)
                    ]
                    response = await asyncio.to_thread(self.model.invoke, messages)
                    content = response.content.strip()
                except Exception as e:
                    logger.warning(f"GenAI call failed: {e}, using mock")
                    content = json.dumps({
                        "refined_prompt": prompt,
                        "reasoning": "Mock mitigation response",
                        "changes_made": "Mock changes",
                        "expected_improvement": 10.0
                    })
            else:
                content = json.dumps({
                    "refined_prompt": prompt,
                    "reasoning": "Mock mitigation response - no GenAI API key configured",
                    "changes_made": "Mock changes for demo",
                    "expected_improvement": 10.0
                })
            
            # Parse JSON response
            try:
                # Extract JSON from markdown code blocks if present
                if "```json" in content:
                    content = content.split("```json")[1].split("```")[0].strip()
                elif "```" in content:
                    content = content.split("```")[1].split("```")[0].strip()
                
                result = json.loads(content)
                return result
                
            except json.JSONDecodeError as e:
                logger.error(f"Failed to parse JSON response: {e}")
                logger.error(f"Response content: {content[:500]}")
                raise ValueError(f"Invalid JSON response from GenAI: {e}")
                
        except Exception as e:
            logger.error(f"Error generating mitigation prompt: {e}", exc_info=True)
            raise


# Global service instance
genai_service = GenAIService()

