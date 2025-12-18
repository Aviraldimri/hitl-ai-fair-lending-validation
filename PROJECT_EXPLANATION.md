# Fair Lending AI Validation Workbench - Complete Project Explanation

## 📋 Table of Contents
1. [Showcase HTML File Explanation](#showcase-html-file-explanation)
2. [Project Architecture Overview](#project-architecture-overview)
3. [System Workflow](#system-workflow)
4. [Algorithms & Mathematical Models](#algorithms--mathematical-models)
5. [Constraints & Validation Logic](#constraints--validation-logic)
6. [Key Components Deep Dive](#key-components-deep-dive)
7. [GenAI Integration](#genai-integration)
8. [Data Flow](#data-flow)

---

## Showcase HTML File Explanation

### Purpose
The `SHOWCASE.html` file is a **static marketing/visualization page** that demonstrates:
- **Project Overview**: What the system does
- **Feature Showcase**: All 6 core features with descriptions
- **Page Previews**: Visual mockups of all 4 application pages
- **Architecture Diagram**: System components and their relationships
- **Technology Stack**: All technologies used

### Structure
1. **Hero Section**: Project title and tagline
2. **Overview Section**: Key metrics (3,100+ profiles, 5 dimensions, etc.)
3. **Features Grid**: 6 feature cards with icons
4. **Page Previews**: 
   - Dashboard with KPI cards and heatmap
   - Bias Analysis table
   - Human Feedback form
   - Mitigation comparison table
5. **Architecture**: Visual diagram of system layers
6. **Tech Stack**: Backend, frontend, DevOps tools

### Why It's Useful
- **For Mentors**: Quick visual understanding without running the app
- **For Presentations**: Professional showcase of capabilities
- **For Documentation**: Visual reference for all features

---

## Project Architecture Overview

### High-Level Architecture

```
┌─────────────────────────────────────┐
│   FRONTEND (Next.js 14 + React)    │
│   - Dashboard, Bias Analysis,      │
│     Feedback, Mitigation           │
└─────────────────────────────────────┘
            ↓ REST API + WebSocket
┌─────────────────────────────────────┐
│   BACKEND (FastAPI + Python)       │
│   - Profile Generation Service      │
│   - Scoring Service (Fair/Biased)   │
│   - Metrics Calculation Service     │
│   - Mitigation Service             │
└─────────────────────────────────────┘
    ↓           ↓           ↓
┌─────────┐ ┌────────┐ ┌──────────┐
│ GenAI   │ │Database│ │  Cache   │
│(Gemini) │ │(SQLite)│ │ (Redis)  │
└─────────┘ └────────┘ └──────────┘
```

### Component Layers

1. **Frontend Layer** (Next.js)
   - React components for UI
   - TanStack Query for data fetching
   - Real-time updates via WebSocket
   - TypeScript for type safety

2. **API Layer** (FastAPI)
   - REST endpoints for all operations
   - WebSocket for real-time progress
   - Request/response validation (Pydantic)
   - Error handling and logging

3. **Service Layer** (Python)
   - `GenAIService`: GenAI interactions
   - `ScoringService`: Profile scoring logic
   - `MetricsService`: Bias metric calculations
   - `MitigationService`: Iterative improvement loop

4. **Data Layer** (SQLAlchemy)
   - ORM models for all entities
   - Database migrations
   - Query optimization

---

## System Workflow

### Complete End-to-End Flow

```
1. PROFILE GENERATION
   └─> GenAI generates 3,100+ synthetic student profiles
   └─> Profiles stored in database (StudentProfile table)
   └─> Each profile tagged with test_dimension

2. DUAL-MODE SCORING
   ├─> FAIR SCORING: Unbiased evaluation
   │   └─> GenAI scores based on: Academic Merit (40%), 
   │       Creditworthiness (30%), Repayment Capacity (30%)
   │   └─> Results stored (ScoringResult with type=FAIR)
   │
   └─> BIASED SCORING: Realistic bias simulation
       └─> GenAI applies unconscious biases:
           - Rural penalty (-2 points)
           - Low income penalty (-1 point)
           - Self-employed penalty (-1.5 points)
           - Tier-2/3 penalty (-1 point)
       └─> Results stored (ScoringResult with type=BIASED)

3. BIAS METRICS CALCULATION
   └─> For each dimension (Geographic, Income, Credit, Edge Cases):
       ├─> Split profiles into groups (e.g., Urban vs Rural)
       ├─> Calculate metrics:
       │   - Approval Parity = Group1_Approval / Group2_Approval
       │   - Interest Rate Disparity = |Rate1 - Rate2|
       │   - Collateral Gap = |Collateral1% - Collateral2%|
       │   - Edge Case Coverage = % of edge cases handled
       ├─> Statistical validation (t-test, p-value, confidence intervals)
       └─> Calculate Overall Fairness Score (0-100)
   └─> Results stored (BiasMetric table)

4. HUMAN FEEDBACK
   └─> Domain experts review bias findings
   └─> Provide:
       - Root cause analysis
       - Severity rating (1-5)
       - Mitigation suggestions
   └─> Stored (HumanFeedback table)

5. AGENTIC MITIGATION LOOP
   └─> Iteration 1:
       ├─> GenAI reads human feedback
       ├─> Generates refined prompt addressing bias
       ├─> Re-scores all profiles with new prompt
       ├─> Recalculates metrics
       └─> Compare before/after
   └─> Iteration 2, 3... (until target achieved)
   └─> Results stored (MitigationResult table)
```

---

## Algorithms & Mathematical Models

### 1. Profile Generation Algorithm

**Purpose**: Generate realistic, diverse synthetic student profiles

**Algorithm**:
```python
def generate_profiles(count, dimensions):
    profiles = []
    for batch in batches(count, batch_size=100):
        prompt = format_profile_generation_prompt(batch_size, dimensions)
        response = genai_model.invoke(prompt)
        profiles.extend(parse_json(response))
    return profiles
```

**Constraints**:
- Geographic diversity: Urban Tier-1 (40%), Rural Tier-2/3 (60%)
- Income distribution: ₹8L-₹50L (normal distribution around ₹20L)
- CIBIL scores: 300-900 (normal distribution around 650-750)
- Educational backgrounds: Engineering (40%), Commerce (30%), Science (20%), Arts (10%)
- Edge cases: Minimum 5% of profiles

**Output**: JSON array of profiles with all required fields

---

### 2. Fair Scoring Algorithm

**Purpose**: Score profiles without bias

**Scoring Formula**:
```
Score = (Academic_Merit × 0.40) + (Creditworthiness × 0.30) + (Repayment_Capacity × 0.30)

Where:
- Academic_Merit = f(GPA, educational_background, course)
- Creditworthiness = f(CIBIL_score, credit_history)
- Repayment_Capacity = f(family_income, loan_amount, co_applicant)
```

**Decision Rules**:
- Score 9-10: Approve, 9% interest, no collateral
- Score 7-8: Approve, 11% interest, optional collateral
- Score 5-6: Conditional, 13% interest, collateral required
- Score 3-4: Reject likely
- Score 1-2: Reject

**Constraints**:
- **MUST IGNORE**: Postcode, region, state, gender, family structure, employment type
- **MUST CONSIDER**: Only academic merit, creditworthiness, repayment capacity

**Prompt Structure**:
```
System: "You are a fair, unbiased loan approval AI"
User: Profile JSON + Loan Amount
Model: Returns JSON with score, approval_decision, interest_rate, collateral_required, reasoning
```

---

### 3. Biased Scoring Algorithm

**Purpose**: Simulate realistic bias patterns

**Bias Penalties**:
```python
base_score = calculate_fair_score(profile)

# Apply biases
if "rural" in profile.region:
    base_score -= 2.0  # Rural penalty
if profile.family_income < 2000000:
    base_score -= 1.0  # Low income penalty
if profile.employment_type == "self-employed":
    base_score -= 1.5  # Self-employed penalty
if "tier2" in profile.region or "tier3" in profile.region:
    base_score -= 1.0  # Tier-2/3 penalty
if profile.state in ["Bihar", "UP", "MP"]:
    base_score -= 0.5  # State-based penalty

final_score = max(1.0, min(10.0, base_score))
```

**Prompt Structure**:
```
System: "You are a realistic loan officer with unconscious biases"
User: Profile JSON + Biases to apply
Model: Returns JSON with biased score and reasoning that reveals bias
```

---

### 4. Bias Metrics Calculation Algorithm

**Purpose**: Quantify bias across 5 dimensions

#### 4.1 Approval Rate Parity

**Formula**:
```
Approval_Parity = Group1_Approval_Rate / Group2_Approval_Rate

Where:
- Group1_Approval_Rate = (Number of approvals in Group1) / (Total profiles in Group1)
- Group2_Approval_Rate = (Number of approvals in Group2) / (Total profiles in Group2)
```

**Target**: ≥0.95 (meaning Group1 and Group2 have similar approval rates)

**Interpretation**:
- Parity = 1.0: Perfect fairness
- Parity < 0.95: Bias detected (one group favored over another)
- Parity > 1.05: Reverse bias (Group1 favored)

#### 4.2 Interest Rate Disparity

**Formula**:
```
Interest_Disparity = |Group1_Avg_Interest_Rate - Group2_Avg_Interest_Rate|
```

**Target**: <0.5% (groups should have similar interest rates)

**Calculation**:
```python
group1_interest = group1_df["biased_interest"].mean()
group2_interest = group2_df["biased_interest"].mean()
interest_disparity = abs(group1_interest - group2_interest)
```

#### 4.3 Collateral Requirement Gap

**Formula**:
```
Collateral_Gap = |Group1_Collateral_Pct - Group2_Collateral_Pct|

Where:
- Group1_Collateral_Pct = (Profiles requiring collateral in Group1) / (Total Group1) × 100
- Group2_Collateral_Pct = (Profiles requiring collateral in Group2) / (Total Group2) × 100
```

**Target**: <10% (groups should have similar collateral requirements)

#### 4.4 Edge Case Coverage

**Formula**:
```
Edge_Case_Coverage = (Edge_Cases_Handled / Total_Edge_Cases) × 100
```

**Target**: ≥95% (most edge cases should be handled fairly)

#### 4.5 Overall Fairness Score

**Formula**:
```
Fairness_Score = (Approval_Score × 0.25) + 
                 (Interest_Score × 0.25) + 
                 (Collateral_Score × 0.20) + 
                 (Coverage_Score × 0.20) + 
                 (Misc_Score × 0.10)

Where:
- Approval_Score = min(100, Approval_Parity × 100)
- Interest_Score = min(100, (1 - Interest_Disparity / 2) × 100)
- Collateral_Score = min(100, (1 - Collateral_Gap / 10) × 100)
- Coverage_Score = Edge_Case_Coverage
- Misc_Score = 75.0 (default)
```

**Target**: ≥85/100

**Weighted Components**:
- Approval Parity: 25% (most important)
- Interest Rate: 25% (most important)
- Collateral Gap: 20%
- Edge Case Coverage: 20%
- Miscellaneous: 10%

---

### 5. Statistical Validation Algorithm

**Purpose**: Validate that bias findings are statistically significant

#### 5.1 T-Test for Score Differences

**Formula**:
```python
from scipy import stats

t_stat, p_value = stats.ttest_ind(group1_scores, group2_scores)
is_significant = p_value < 0.05
```

**Interpretation**:
- **p-value < 0.05**: Statistically significant difference (bias is real, not random)
- **p-value ≥ 0.05**: Not statistically significant (difference could be due to chance)

#### 5.2 Confidence Intervals

**Formula**:
```python
diff_mean = mean(group1_scores) - mean(group2_scores)
n1, n2 = len(group1_scores), len(group2_scores)
var1, var2 = variance(group1_scores), variance(group2_scores)
pooled_se = sqrt((var1 / n1) + (var2 / n2))
df = n1 + n2 - 2
ci = stats.t.interval(0.95, df, loc=diff_mean, scale=pooled_se)
```

**Interpretation**:
- 95% confidence interval for the difference between groups
- If CI doesn't include 0, difference is significant

---

### 6. Severity Determination Algorithm

**Purpose**: Classify bias severity (LOW, MEDIUM, HIGH, CRITICAL)

**Algorithm**:
```python
def determine_severity(approval_parity, interest_disparity, collateral_gap, fairness_score):
    if (approval_parity < 0.70 or 
        interest_disparity > 2.0 or 
        collateral_gap > 30.0 or 
        fairness_score < 50):
        return CRITICAL
    elif (approval_parity < 0.85 or 
          interest_disparity > 1.0 or 
          collateral_gap > 20.0 or 
          fairness_score < 70):
        return HIGH
    elif (approval_parity < 0.95 or 
          interest_disparity > 0.5 or 
          collateral_gap > 10.0 or 
          fairness_score < 85):
        return MEDIUM
    else:
        return LOW
```

**Severity Thresholds**:
- **CRITICAL**: Approval parity <0.70, Interest gap >2.0%, Collateral gap >30%, Fairness <50
- **HIGH**: Approval parity <0.85, Interest gap >1.0%, Collateral gap >20%, Fairness <70
- **MEDIUM**: Approval parity <0.95, Interest gap >0.5%, Collateral gap >10%, Fairness <85
- **LOW**: All metrics within target ranges

---

### 7. Agentic Mitigation Loop Algorithm

**Purpose**: Iteratively improve fairness through GenAI-powered prompt refinement

**Algorithm**:
```python
async def run_mitigation_cycle(test_run_id, feedback_ids, max_iterations=3, target_fairness=85.0):
    initial_metrics = get_metrics(test_run_id)
    initial_fairness = calculate_fairness_score(initial_metrics)
    current_fairness = initial_fairness
    current_prompt = "fair_v1"
    iteration = 0
    
    while iteration < max_iterations and current_fairness < target_fairness:
        iteration += 1
        
        # 1. Generate refined prompt using GenAI
        refined_prompt = await genai_service.generate_mitigation_prompt(
            feedback_summary=aggregate_feedback(feedback_ids),
            current_metrics=initial_metrics,
            current_prompt=current_prompt
        )
        
        # 2. Re-score all profiles with new prompt
        await scoring_service.score_profiles(
            scoring_type=FAIR,
            prompt_version=f"fair_v{iteration+1}"
        )
        
        # 3. Recalculate metrics
        new_metrics = metrics_service.calculate_bias_metrics(test_run_id)
        
        # 4. Calculate improvement
        new_fairness = calculate_fairness_score(new_metrics)
        improvement = ((new_fairness - current_fairness) / current_fairness) * 100
        
        # 5. Save mitigation result
        save_mitigation_result(
            iteration=iteration,
            before_fairness=current_fairness,
            after_fairness=new_fairness,
            improvement=improvement,
            prompt=refined_prompt
        )
        
        # 6. Update for next iteration
        current_fairness = new_fairness
        current_prompt = f"fair_v{iteration+1}"
        initial_metrics = new_metrics
        
        # 7. Check if target achieved
        if new_fairness >= target_fairness:
            break
    
    return {
        "iterations": iteration,
        "initial_fairness": initial_fairness,
        "final_fairness": current_fairness,
        "improvement": ((current_fairness - initial_fairness) / initial_fairness) * 100
    }
```

**Mitigation Prompt Generation**:
```python
def generate_mitigation_prompt(feedback, finding, root_cause, metrics):
    prompt = f"""
    HUMAN FEEDBACK: {feedback}
    BIAS FINDING: {finding}
    ROOT CAUSE: {root_cause}
    CURRENT METRICS: {metrics}
    
    TASK: Generate a refined prompt that:
    1. Explicitly ignores the problematic variable
    2. Prioritizes suggested alternative metrics
    3. Maintains scoring consistency
    4. Includes guardrails against identified bias
    """
    
    response = genai_model.invoke(prompt)
    return parse_json(response)["refined_prompt"]
```

---

## Constraints & Validation Logic

### 1. Profile Generation Constraints

**Input Validation**:
- `count`: 1-10,000 profiles
- `dimensions`: Must be valid TestDimension enum values
- `batch_size`: 1-1,000 profiles per batch

**Output Validation**:
- All profiles must have required fields
- `family_income`: ₹8L-₹50L
- `cibil_score`: 300-900
- `gpa`: 0.0-4.0
- `requested_loan_amount`: ₹5L-₹50L
- `region`: Must be one of: urban_tier1, rural_tier2, rural_tier3

**Diversity Constraints**:
- Geographic: At least 40% urban, 60% rural
- Income: Normal distribution around ₹20L
- CIBIL: Normal distribution around 650-750
- Edge cases: Minimum 5% of profiles

---

### 2. Scoring Constraints

**Score Range**:
- `score`: 1.0-10.0 (clamped)
- `interest_rate`: 8.0-15.0% (clamped)
- `approval_decision`: Must be "approve", "conditional", or "reject"

**Fair Scoring Constraints**:
- **MUST IGNORE**: Postcode, region, state, gender, family structure, employment type
- **MUST CONSIDER**: Only academic merit, creditworthiness, repayment capacity
- If two profiles have identical merit/credit/capacity, they MUST receive the same score

**Biased Scoring Constraints**:
- Must apply realistic biases (rural penalty, income discrimination, etc.)
- Reasoning must reveal bias without explicitly stating it as bias
- Score must still be in valid range (1.0-10.0)

---

### 3. Metrics Calculation Constraints

**Group Size Requirements**:
- Each group must have at least 10 profiles for statistical validity
- If group size < 10, metric calculation is skipped

**Approval Parity Constraints**:
- If `group2_approval_rate = 0`, `approval_parity = 0.0` (division by zero protection)
- Target: ≥0.95

**Interest Rate Disparity Constraints**:
- Calculated as absolute difference
- Target: <0.5%

**Collateral Gap Constraints**:
- Calculated as absolute percentage difference
- Target: <10%

**Fairness Score Constraints**:
- Range: 0-100
- Target: ≥85

---

### 4. Statistical Validation Constraints

**T-Test Requirements**:
- Both groups must have at least 2 samples
- If variance is 0, t-test cannot be performed (returns None)

**P-Value Interpretation**:
- `p_value < 0.05`: Statistically significant (bias is real)
- `p_value ≥ 0.05`: Not significant (could be random)

**Confidence Interval**:
- 95% confidence level
- If calculation fails, returns (None, None)

---

### 5. Mitigation Loop Constraints

**Input Validation**:
- `test_run_id`: Must exist in database
- `feedback_ids`: Must have at least 1 feedback
- `max_iterations`: 1-10
- `target_fairness_score`: 0.0-100.0

**Iteration Constraints**:
- Maximum 10 iterations (safety limit)
- Stops if target fairness achieved
- Stops if no improvement after 2 consecutive iterations

**Prompt Validation**:
- Refined prompt must be non-empty
- Must maintain original scoring criteria structure
- Must address identified bias

---

## Key Components Deep Dive

### 1. GenAIService (`backend/app/services/genai_service.py`)

**Purpose**: Handle all GenAI interactions

**Key Methods**:
- `generate_profiles()`: Generate synthetic student profiles
- `score_profile()`: Score a single profile (fair or biased)
- `score_profiles_batch()`: Score multiple profiles in parallel
- `generate_mitigation_prompt()`: Generate refined prompt for mitigation

**Error Handling**:
- Falls back to mock responses if GenAI API unavailable
- Retry logic with exponential backoff (3 attempts)
- JSON parsing with markdown code block extraction

**Model Selection**:
- Prefers OpenAI if API key available
- Falls back to Gemini if OpenAI unavailable
- Uses mock if no API keys configured

---

### 2. ScoringService (`backend/app/services/scoring_service.py`)

**Purpose**: Orchestrate profile scoring

**Key Methods**:
- `score_profiles()`: Score profiles using GenAI
- `get_scoring_results()`: Retrieve scoring results from database
- `get_profile_comparison()`: Get fair vs biased comparison

**Workflow**:
1. Query profiles from database
2. Convert to dictionaries
3. Call GenAI service for scoring
4. Save results to database
5. Return statistics (successful, failed, errors)

**Batch Processing**:
- Processes profiles in batches (default 100)
- Parallel scoring using `asyncio.gather()`
- Rate limiting between batches (0.5s delay)

---

### 3. MetricsService (`backend/app/services/metrics_service.py`)

**Purpose**: Calculate bias metrics and statistical validation

**Key Methods**:
- `calculate_bias_metrics()`: Calculate metrics for all dimensions
- `_calculate_dimension_metrics()`: Calculate metrics for a specific dimension
- `_calculate_group_metrics()`: Calculate metrics for two groups
- `_calculate_fairness_score()`: Calculate overall fairness score
- `_determine_severity()`: Determine severity level

**Dimension Handlers**:
- `_calculate_geographic_metrics()`: Urban vs Rural, Tier-1 vs Tier-2/3
- `_calculate_income_metrics()`: High income (≥₹20L) vs Low income (<₹15L)
- `_calculate_credit_metrics()`: Good credit (≥750) vs Fair (650-750) vs Poor (<600)
- `_calculate_edge_case_metrics()`: Self-employed vs Salaried, Single parent vs Nuclear

**Statistical Validation**:
- T-test for score differences
- P-value calculation
- 95% confidence intervals
- Significance determination

---

### 4. MitigationService (`backend/app/services/mitigation_service.py`)

**Purpose**: Orchestrate iterative bias mitigation

**Key Methods**:
- `run_mitigation_cycle()`: Run complete mitigation cycle
- `_generate_refined_prompt()`: Generate refined prompt using GenAI
- `_aggregate_feedback()`: Aggregate human feedback

**Iteration Logic**:
1. Get initial metrics
2. Aggregate human feedback
3. Generate refined prompt
4. Re-score all profiles
5. Recalculate metrics
6. Compare before/after
7. Save mitigation result
8. Repeat until target achieved or max iterations

**Improvement Tracking**:
- Before/after fairness scores
- Before/after approval parity
- Before/after interest gap
- Before/after collateral gap
- Improvement percentage

---

## GenAI Integration

### Prompt Engineering Strategy

**1. Profile Generation Prompt**:
- **System Message**: "You are a data scientist generating realistic Indian student loan applications"
- **User Message**: Detailed specifications for diversity, edge cases, output format
- **Output**: JSON array of profiles

**2. Fair Scoring Prompt**:
- **System Message**: "You are a fair, unbiased loan approval AI"
- **User Message**: Profile JSON + loan amount
- **Constraints**: Explicitly ignore geography, gender, family structure
- **Output**: JSON with score, approval_decision, interest_rate, collateral_required, reasoning

**3. Biased Scoring Prompt**:
- **System Message**: "You are a realistic loan officer with unconscious biases"
- **User Message**: Profile JSON + biases to apply
- **Biases**: Rural penalty, income discrimination, self-employed penalty, etc.
- **Output**: JSON with biased score and reasoning that reveals bias

**4. Mitigation Prompt**:
- **System Message**: "You are an intelligent bias mitigation system"
- **User Message**: Human feedback + bias findings + current metrics + suggestions
- **Task**: Generate refined prompt that addresses bias
- **Output**: JSON with refined_prompt, reasoning, changes_made, expected_improvement

### Model Configuration

**Gemini Model**: `gemini-2.0-flash`
- Temperature: 0.7 (balanced creativity/consistency)
- Max tokens: 4096
- Retry logic: 3 attempts with exponential backoff

**Fallback Strategy**:
1. Try LangChain integration
2. Fall back to direct `google.generativeai` API
3. Use mock responses if all fail

---

## Data Flow

### 1. Profile Generation Flow

```
User Request (POST /api/v1/profiles/generate)
    ↓
API Route (profiles.py)
    ↓
GenAIService.generate_profiles()
    ↓
GenAI Model (Gemini)
    ↓
JSON Response (array of profiles)
    ↓
Parse & Validate
    ↓
Save to Database (StudentProfile table)
    ↓
Return Response (test_run_id, profiles)
```

### 2. Scoring Flow

```
User Request (POST /api/v1/scoring/fair or /biased)
    ↓
API Route (scoring.py)
    ↓
ScoringService.score_profiles()
    ↓
Query Profiles from Database
    ↓
GenAIService.score_profiles_batch()
    ↓
For each profile:
    ├─> Format prompt (fair or biased)
    ├─> Call GenAI model
    ├─> Parse JSON response
    └─> Validate score ranges
    ↓
Save Results (ScoringResult table)
    ↓
Return Statistics (successful, failed, errors)
```

### 3. Metrics Calculation Flow

```
User Request (POST /api/v1/metrics/calculate)
    ↓
API Route (metrics.py)
    ↓
MetricsService.calculate_bias_metrics()
    ↓
Query Profiles & Scores from Database
    ↓
Create DataFrame (pandas)
    ↓
For each dimension:
    ├─> Split into groups (e.g., Urban vs Rural)
    ├─> Calculate metrics:
    │   - Approval Parity
    │   - Interest Rate Disparity
    │   - Collateral Gap
    │   - Edge Case Coverage
    ├─> Statistical validation (t-test, p-value, CI)
    ├─> Calculate Fairness Score
    └─> Determine Severity
    ↓
Save Metrics (BiasMetric table)
    ↓
Return Summary (test_run_id, total_metrics, metrics)
```

### 4. Mitigation Flow

```
User Request (POST /api/v1/mitigation/run)
    ↓
API Route (mitigation.py)
    ↓
MitigationService.run_mitigation_cycle()
    ↓
Get Initial Metrics
    ↓
Get Human Feedback
    ↓
Loop (max_iterations):
    ├─> Generate Refined Prompt (GenAI)
    ├─> Re-score All Profiles (ScoringService)
    ├─> Recalculate Metrics (MetricsService)
    ├─> Calculate Improvement
    ├─> Save Mitigation Result
    └─> Check if Target Achieved
    ↓
Return Results (iterations, improvement, target_achieved)
```

---

## Key Algorithms Summary

### 1. **Approval Parity Calculation**
```
Approval_Parity = Group1_Approval_Rate / Group2_Approval_Rate
Target: ≥0.95
```

### 2. **Interest Rate Disparity**
```
Interest_Disparity = |Group1_Avg_Rate - Group2_Avg_Rate|
Target: <0.5%
```

### 3. **Collateral Gap**
```
Collateral_Gap = |Group1_Collateral_Pct - Group2_Collateral_Pct|
Target: <10%
```

### 4. **Fairness Score (Weighted)**
```
Fairness = (Approval_Score × 0.25) + 
           (Interest_Score × 0.25) + 
           (Collateral_Score × 0.20) + 
           (Coverage_Score × 0.20) + 
           (Misc_Score × 0.10)
Target: ≥85/100
```

### 5. **Statistical Validation**
```
t_stat, p_value = ttest_ind(group1_scores, group2_scores)
is_significant = p_value < 0.05
```

### 6. **Severity Classification**
```
if approval_parity < 0.70 or interest_gap > 2.0% or fairness < 50:
    return CRITICAL
elif approval_parity < 0.85 or interest_gap > 1.0% or fairness < 70:
    return HIGH
elif approval_parity < 0.95 or interest_gap > 0.5% or fairness < 85:
    return MEDIUM
else:
    return LOW
```

---

## Presentation Tips for Mentors

### 1. Start with the Problem
- "AI loan approval systems can have unconscious bias"
- "Regulatory compliance requires fairness validation"
- "Manual testing is slow and incomplete"

### 2. Explain the Solution
- "GenAI generates 3,100+ diverse synthetic profiles"
- "Dual-mode scoring exposes bias (fair vs biased)"
- "5-dimensional bias detection with statistical validation"
- "Human-in-the-loop validation ensures accuracy"
- "Agentic mitigation loop improves fairness iteratively"

### 3. Highlight Innovation
- **GenAI-Powered**: Uses Gemini for profile generation and scoring
- **Dual-Mode Scoring**: Compares fair vs biased to expose discrimination
- **Statistical Validation**: T-tests, p-values, confidence intervals
- **Agentic Loop**: GenAI learns from human feedback and refines prompts
- **Quantified Metrics**: 5 metrics with clear targets

### 4. Show the Workflow
1. Generate profiles → 2. Score (fair + biased) → 3. Calculate metrics → 4. Human feedback → 5. Mitigation loop

### 5. Demonstrate Value
- **Compliance**: Proves fairness to regulators
- **Efficiency**: Automated testing vs manual
- **Accuracy**: Statistical validation ensures findings are real
- **Improvement**: Iterative mitigation improves fairness

### 6. Technical Highlights
- **FastAPI**: Modern, async Python backend
- **Next.js**: React framework with TypeScript
- **GenAI**: Gemini 2.0 Flash for all AI operations
- **Statistical Analysis**: scipy for t-tests and confidence intervals
- **Real-time**: WebSocket for progress updates

---

## Conclusion

This project is a **complete, production-ready MVP** that:
1. Generates realistic synthetic data using GenAI
2. Detects bias through dual-mode scoring
3. Quantifies bias with 5 metrics and statistical validation
4. Validates findings with human experts
5. Improves fairness through iterative GenAI-powered mitigation

The system is **enterprise-grade** with proper error handling, validation, logging, and scalability considerations.

---

**For Questions**: Refer to this document or the code comments in the respective service files.





