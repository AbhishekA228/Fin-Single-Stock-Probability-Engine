"""
Custom exceptions for INFY-PROBE
Provides domain-specific exception handling
"""

from typing import Optional, Dict, Any


class InfyProbeException(Exception):
    """Base exception for INFY-PROBE"""
    
    def __init__(
        self,
        message: str,
        error_code: str = "UNKNOWN_ERROR",
        details: Optional[Dict[str, Any]] = None
    ):
        self.message = message
        self.error_code = error_code
        self.details = details or {}
        super().__init__(self.message)
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert exception to dictionary for API response"""
        return {
            "error": self.error_code,
            "message": self.message,
            "details": self.details
        }


class DataFetchError(InfyProbeException):
    """Raised when unable to fetch market or fundamental data"""
    
    def __init__(self, message: str, ticker: str = "", details: Optional[Dict] = None):
        super().__init__(
            message=message,
            error_code="DATA_FETCH_ERROR",
            details={"ticker": ticker, **(details or {})}
        )


class DataValidationError(InfyProbeException):
    """Raised when data validation fails"""
    
    def __init__(self, message: str, field: str = "", details: Optional[Dict] = None):
        super().__init__(
            message=message,
            error_code="DATA_VALIDATION_ERROR",
            details={"field": field, **(details or {})}
        )


class FeatureComputationError(InfyProbeException):
    """Raised when feature computation fails"""
    
    def __init__(self, message: str, feature: str = "", details: Optional[Dict] = None):
        super().__init__(
            message=message,
            error_code="FEATURE_COMPUTATION_ERROR",
            details={"feature": feature, **(details or {})}
        )


class ProbabilityComputationError(InfyProbeException):
    """Raised when probability computation fails"""
    
    def __init__(self, message: str, details: Optional[Dict] = None):
        super().__init__(
            message=message,
            error_code="PROBABILITY_COMPUTATION_ERROR",
            details=details
        )


class ConfigurationError(InfyProbeException):
    """Raised when configuration is invalid"""
    
    def __init__(self, message: str, setting: str = "", details: Optional[Dict] = None):
        super().__init__(
            message=message,
            error_code="CONFIGURATION_ERROR",
            details={"setting": setting, **(details or {})}
        )


class AnalysisError(InfyProbeException):
    """Raised when overall analysis fails"""
    
    def __init__(self, message: str, details: Optional[Dict] = None):
        super().__init__(
            message=message,
            error_code="ANALYSIS_ERROR",
            details=details
        )
