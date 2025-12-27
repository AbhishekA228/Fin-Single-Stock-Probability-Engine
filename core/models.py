"""
Type definitions and data models for INFY-PROBE
Provides type safety and validation across the application
"""

from typing import Dict, NamedTuple, Optional, Tuple, Any
from dataclasses import dataclass
import pandas as pd
from pydantic import BaseModel, Field, validator


# ===== TYPE ALIASES =====
TickerSymbol = str
DatetimeIndex = pd.DatetimeIndex
MarketData = pd.DataFrame


# ===== NAMEDTUPLES =====
class FeatureScores(NamedTuple):
    """Container for all feature scores"""
    earnings: float
    valuation: float
    relative_strength: float
    risk: float
    institutional: float


class Probabilities(NamedTuple):
    """Container for probability estimates"""
    outperformance: float
    positive_return: float
    drawdown_risk: float


# ===== PYDANTIC MODELS (FOR API) =====
class FeatureScoresResponse(BaseModel):
    """API response model for feature scores"""
    earnings: float = Field(..., ge=0, le=1, description="Earnings momentum score")
    valuation: float = Field(..., ge=0, le=1, description="Valuation score")
    relative_strength: float = Field(..., ge=0, le=1, description="Relative strength score")
    risk: float = Field(..., ge=0, le=1, description="Risk score")
    institutional: float = Field(..., ge=0, le=1, description="Institutional signal score")
    
    class Config:
        schema_extra = {
            "example": {
                "earnings": 0.65,
                "valuation": 0.55,
                "relative_strength": 0.70,
                "risk": 0.35,
                "institutional": 0.60
            }
        }


class ProbabilitiesResponse(BaseModel):
    """API response model for probabilities"""
    outperformance: float = Field(
        ..., ge=0, le=1,
        description="Probability of outperforming benchmark"
    )
    positive_return: float = Field(
        ..., ge=0, le=1,
        description="Probability of positive returns"
    )
    drawdown_risk: float = Field(
        ..., ge=0, le=1,
        description="Probability of significant drawdown"
    )
    
    class Config:
        schema_extra = {
            "example": {
                "outperformance": 0.60,
                "positive_return": 0.72,
                "drawdown_risk": 0.28
            }
        }


class GuidanceResponse(BaseModel):
    """API response model for investment guidance"""
    action: str = Field(
        ...,
        description="Investment action (ENTER/ADD, HOLD, REDUCE/EXIT, AVOID)"
    )
    confidence: float = Field(
        ..., ge=0, le=1,
        description="Confidence level of the guidance"
    )
    rationale: str = Field(
        ..., description="Reason for the guidance"
    )
    
    class Config:
        schema_extra = {
            "example": {
                "action": "ENTER / ADD",
                "confidence": 0.68,
                "rationale": "Strong outperformance probability with controlled drawdown risk"
            }
        }


class PositionSizingResponse(BaseModel):
    """API response model for position sizing"""
    suggested_position_size: float = Field(
        ..., ge=0,
        description="Suggested position size in currency units"
    )
    position_percentage: float = Field(
        ..., ge=0, le=1,
        description="Position size as percentage of capital"
    )
    risk_adjusted: bool = Field(
        default=True,
        description="Whether sizing is risk-adjusted"
    )
    
    class Config:
        schema_extra = {
            "example": {
                "suggested_position_size": 18750.00,
                "position_percentage": 0.1875,
                "risk_adjusted": True
            }
        }


class AnalysisRequest(BaseModel):
    """API request model for analysis"""
    capital: float = Field(
        ..., gt=0,
        description="Available capital for investment"
    )
    ticker: Optional[str] = Field(
        default=None,
        description="Stock ticker (uses default if not specified)"
    )
    benchmark: Optional[str] = Field(
        default=None,
        description="Benchmark ticker (uses default if not specified)"
    )
    horizon_months: Optional[int] = Field(
        default=None, ge=1, le=120,
        description="Investment horizon in months"
    )
    
    @validator("capital")
    def capital_must_be_positive(cls, v):
        if v <= 0:
            raise ValueError("Capital must be positive")
        return v
    
    class Config:
        schema_extra = {
            "example": {
                "capital": 100000,
                "ticker": "INFY.NS",
                "benchmark": "^NSEI"
            }
        }


class AnalysisResponse(BaseModel):
    """Complete API response model for analysis"""
    timestamp: str = Field(
        ..., description="Analysis timestamp (ISO 8601)"
    )
    ticker: str = Field(
        ..., description="Stock ticker analyzed"
    )
    benchmark: str = Field(
        ..., description="Benchmark used"
    )
    capital: float = Field(
        ..., description="Capital analyzed"
    )
    scores: FeatureScoresResponse = Field(
        ..., description="Feature scores"
    )
    probabilities: ProbabilitiesResponse = Field(
        ..., description="Probability estimates"
    )
    guidance: GuidanceResponse = Field(
        ..., description="Investment guidance"
    )
    positioning: PositionSizingResponse = Field(
        ..., description="Position sizing recommendation"
    )
    data_quality: Dict[str, Any] = Field(
        default_factory=dict,
        description="Data quality metrics"
    )
    
    class Config:
        schema_extra = {
            "description": "Comprehensive analysis result with all probability estimates and guidance"
        }


class HealthCheckResponse(BaseModel):
    """Health check response model"""
    status: str = Field(default="healthy")
    version: str = Field(..., description="API version")
    timestamp: str = Field(..., description="Health check timestamp")
    environment: str = Field(..., description="Deployment environment")
    
    class Config:
        schema_extra = {
            "example": {
                "status": "healthy",
                "version": "1.0.0",
                "timestamp": "2024-01-01T00:00:00Z",
                "environment": "production"
            }
        }


class ErrorResponse(BaseModel):
    """Standard error response model"""
    error: str = Field(..., description="Error code")
    message: str = Field(..., description="Error message")
    details: Dict[str, Any] = Field(
        default_factory=dict,
        description="Additional error details"
    )
    timestamp: str = Field(..., description="Error timestamp")
    
    class Config:
        schema_extra = {
            "example": {
                "error": "DATA_FETCH_ERROR",
                "message": "Unable to fetch market data for ticker INVALID",
                "details": {"ticker": "INVALID"},
                "timestamp": "2024-01-01T00:00:00Z"
            }
        }
