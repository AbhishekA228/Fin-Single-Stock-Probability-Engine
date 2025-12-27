from pydantic import BaseModel
from typing import Dict

class Scores(BaseModel):
    earnings: float
    valuation: float
    relative_strength: float
    risk: float
    institutional: float

class Probabilities(BaseModel):
    outperformance: float
    positive_return: float
    drawdown_risk: float

class AnalyzeResponse(BaseModel):
    scores: Scores
    probabilities: Probabilities
    guidance: str
    suggested_position_size: float
