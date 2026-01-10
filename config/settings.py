"""
Configuration management for INFY-PROBE
Supports environment variable overrides for flexibility and deployment
"""

import os
from typing import Dict
try:
    from pydantic_settings import BaseSettings
except ImportError:
    from pydantic import BaseSettings
from pydantic import Field, validator


class Settings(BaseSettings):
    """
    Application settings with environment variable support.
    Can be overridden via environment variables or .env file.
    """
    
    # ===== MARKET CONFIGURATION =====
    TICKER: str = Field(
        default="INFY.NS",
        description="Stock ticker symbol (NSE format)"
    )
    BENCHMARK: str = Field(
        default="^NSEI",
        description="Benchmark index ticker (NIFTY 50)"
    )
    
    # ===== ANALYSIS HORIZON =====
    HORIZON_MONTHS: int = Field(
        default=6,
        ge=1,
        le=120,
        description="Investment horizon in months"
    )
    
    # ===== RISK PARAMETERS =====
    MAX_DRAWDOWN_THRESHOLD: float = Field(
        default=0.25,
        ge=0.05,
        le=0.95,
        description="Maximum acceptable drawdown threshold"
    )
    
    CONFIDENCE_FLOOR: float = Field(
        default=0.35,
        ge=0.0,
        le=1.0,
        description="Minimum probability floor for calibration"
    )
    
    CONFIDENCE_CEILING: float = Field(
        default=0.75,
        ge=0.0,
        le=1.0,
        description="Maximum probability ceiling for calibration"
    )
    
    # ===== FEATURE WEIGHTS =====
    EARNINGS_WEIGHT: float = Field(
        default=0.30,
        ge=0.0,
        le=1.0,
        description="Weight for earnings momentum feature"
    )
    RELATIVE_STRENGTH_WEIGHT: float = Field(
        default=0.20,
        ge=0.0,
        le=1.0,
        description="Weight for relative strength feature"
    )
    VALUATION_WEIGHT: float = Field(
        default=0.20,
        ge=0.0,
        le=1.0,
        description="Weight for valuation feature"
    )
    RISK_WEIGHT: float = Field(
        default=0.15,
        ge=0.0,
        le=1.0,
        description="Weight for risk feature"
    )
    INSTITUTIONAL_WEIGHT: float = Field(
        default=0.15,
        ge=0.0,
        le=1.0,
        description="Weight for institutional signal feature"
    )
    
    # ===== DATA PARAMETERS =====
    DATA_PERIOD: str = Field(
        default="10y",
        description="Historical data period for analysis"
    )
    LOOKBACK_DAYS: int = Field(
        default=126,
        ge=20,
        le=500,
        description="Lookback window for technical analysis (approx 6 months)"
    )
    
    # ===== API CONFIGURATION =====
    API_TITLE: str = Field(
        default="INFY-PROBE",
        description="API application title"
    )
    API_VERSION: str = Field(
        default="1.0.0",
        description="API version"
    )
    API_DESCRIPTION: str = Field(
        default="Probability-based decision intelligence engine for institutional single-stock investing",
        description="API description"
    )
    
    # ===== LOGGING =====
    LOG_LEVEL: str = Field(
        default="INFO",
        description="Logging level (DEBUG, INFO, WARNING, ERROR, CRITICAL)"
    )
    
    # ===== ENVIRONMENT =====
    ENVIRONMENT: str = Field(
        default="development",
        description="Environment (development, staging, production)"
    )
    DEBUG: bool = Field(
        default=False,
        description="Debug mode flag"
    )
    
    @validator("CONFIDENCE_CEILING")
    def ceiling_greater_than_floor(cls, v, values):
        """Ensure ceiling > floor"""
        if "CONFIDENCE_FLOOR" in values and v <= values["CONFIDENCE_FLOOR"]:
            raise ValueError("CONFIDENCE_CEILING must be greater than CONFIDENCE_FLOOR")
        return v
    
    @property
    def WEIGHTS(self) -> Dict[str, float]:
        """Return feature weights as dictionary"""
        weights = {
            "earnings": self.EARNINGS_WEIGHT,
            "relative_strength": self.RELATIVE_STRENGTH_WEIGHT,
            "valuation": self.VALUATION_WEIGHT,
            "risk": self.RISK_WEIGHT,
            "institutional": self.INSTITUTIONAL_WEIGHT,
        }
        total = sum(weights.values())
        if total != 1.0:
            # Normalize if not exactly 1.0
            weights = {k: v / total for k, v in weights.items()}
        return weights
    
    class Config:
        env_file = ".env"
        case_sensitive = True


# Global settings instance
settings = Settings()
