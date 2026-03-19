from pydantic import BaseModel, Field

# --- OUTPUT MODELS (What the API will return) ---
class ScoreDimension(BaseModel):
    score: int = Field(..., ge=0, le=100, description="Score out of 100")
    reasoning: str = Field(..., description="Detailed explanation of WHY this score was given.")

class CandidateEvaluation(BaseModel):
    exact_match: ScoreDimension = Field(description="Score for exact keyword matches")
    semantic_similarity: ScoreDimension = Field(description="Score for conceptual skill matches")
    achievement: ScoreDimension = Field(description="Score for the impact and scale of past work")
    ownership: ScoreDimension = Field(description="Score for the level of responsibility shown")
    final_summary: str = Field(description="A brief 2-3 sentence summary of the candidate's fit")