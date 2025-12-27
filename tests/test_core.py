"""
Test suite for INFY-PROBE
"""

import pytest
import numpy as np
import pandas as pd
from datetime import datetime, timedelta

from config.settings import settings
from core.exceptions import *
from data.market_data import validate_dataframe, get_price_data
from features.earnings import earnings_momentum
from features.valuation import valuation_score
from features.risk import drawdown_risk
from probability.engine import compute_probabilities
from probability.calibration import calibrate_probability, calibrate_probabilities
from decision.logic import guidance
from decision.sizing import position_size


class TestSettings:
    """Test configuration"""
    
    def test_settings_loaded(self):
        assert settings.TICKER == "INFY.NS"
        assert settings.BENCHMARK == "^NSEI"
        assert 0 < settings.CONFIDENCE_FLOOR < settings.CONFIDENCE_CEILING < 1


class TestDataValidation:
    """Test data validation functions"""
    
    def test_validate_empty_dataframe(self):
        """Empty dataframe should raise error"""
        df = pd.DataFrame()
        with pytest.raises(DataValidationError):
            validate_dataframe(df, "TEST")
    
    def test_validate_insufficient_rows(self):
        """Too few rows should raise error"""
        dates = pd.date_range('2024-01-01', periods=5)
        df = pd.DataFrame({
            'Open': np.random.rand(5),
            'High': np.random.rand(5),
            'Low': np.random.rand(5),
            'Close': np.random.rand(5),
            'Volume': np.random.rand(5)
        }, index=dates)
        
        with pytest.raises(DataValidationError):
            validate_dataframe(df, "TEST", min_rows=20)
    
    def test_validate_missing_columns(self):
        """Missing columns should raise error"""
        dates = pd.date_range('2024-01-01', periods=30)
        df = pd.DataFrame({
            'Open': np.random.rand(30),
            'Close': np.random.rand(30)
        }, index=dates)
        
        with pytest.raises(DataValidationError):
            validate_dataframe(df, "TEST")
    
    def test_validate_valid_dataframe(self):
        """Valid dataframe should pass"""
        dates = pd.date_range('2024-01-01', periods=100)
        df = pd.DataFrame({
            'Open': np.random.rand(100) * 100,
            'High': np.random.rand(100) * 100,
            'Low': np.random.rand(100) * 100,
            'Close': np.random.rand(100) * 100,
            'Volume': np.random.rand(100) * 1000000
        }, index=dates)
        
        result = validate_dataframe(df, "TEST")
        assert len(result) == 100


class TestFeatures:
    """Test feature engineering functions"""
    
    def test_earnings_momentum_default(self):
        """Should return default when data unavailable"""
        score = earnings_momentum(None)
        assert score == 0.5
    
    def test_earnings_momentum_valid(self):
        """Should return score in [0, 1]"""
        # Create mock financials
        dates = pd.date_range('2023-01-01', periods=4, freq='Q')
        financials = pd.DataFrame({
            'Net Income': [1000, 1100, 1200, 1300]
        }, index=['Net Income'] * 4)
        financials.columns = dates
        
        score = earnings_momentum(financials)
        assert 0 <= score <= 1
    
    def test_valuation_score_default(self):
        """Should return default when data unavailable"""
        score = valuation_score(None)
        assert score == 0.5
    
    def test_valuation_score_low_pe(self):
        """Low P/E should have high score"""
        info = {'trailingPE': 12}
        score = valuation_score(info)
        assert score > 0.65
    
    def test_valuation_score_high_pe(self):
        """High P/E should have low score"""
        info = {'trailingPE': 40}
        score = valuation_score(info)
        assert score < 0.35
    
    def test_drawdown_risk_default(self):
        """Should return default when data unavailable"""
        score = drawdown_risk(None)
        assert score == 0.5
    
    def test_drawdown_risk_calculation(self):
        """Should calculate drawdown correctly"""
        prices = pd.Series([100, 110, 105, 95, 100, 90, 95])
        score = drawdown_risk(prices)
        assert 0 <= score <= 1


class TestProbabilities:
    """Test probability engine"""
    
    def test_compute_probabilities_valid(self):
        """Should compute probabilities from valid scores"""
        scores = {
            'earnings': 0.6,
            'valuation': 0.55,
            'relative_strength': 0.7,
            'risk': 0.35,
            'institutional': 0.6
        }
        
        probs = compute_probabilities(scores)
        
        assert 'outperformance' in probs
        assert 'positive_return' in probs
        assert 'drawdown_risk' in probs
        assert all(0 <= p <= 1 for p in probs.values())
    
    def test_compute_probabilities_empty(self):
        """Empty scores should raise error"""
        with pytest.raises(ProbabilityComputationError):
            compute_probabilities({})
    
    def test_calibrate_probability_valid(self):
        """Should calibrate probability"""
        calibrated = calibrate_probability(0.5)
        assert settings.CONFIDENCE_FLOOR <= calibrated <= settings.CONFIDENCE_CEILING
    
    def test_calibrate_probability_invalid(self):
        """Invalid input should raise error"""
        with pytest.raises(ProbabilityComputationError):
            calibrate_probability(1.5)  # > 1
    
    def test_calibrate_probabilities_dict(self):
        """Should calibrate all probabilities in dict"""
        probs = {
            'outperformance': 0.6,
            'positive_return': 0.7,
            'drawdown_risk': 0.3
        }
        
        calibrated = calibrate_probabilities(probs)
        
        assert len(calibrated) == 3
        assert all(settings.CONFIDENCE_FLOOR <= v <= settings.CONFIDENCE_CEILING 
                  for v in calibrated.values())


class TestDecisions:
    """Test decision logic"""
    
    def test_guidance_enter(self):
        """High prob + low risk = ENTER"""
        probs = {
            'outperformance': 0.70,
            'positive_return': 0.75,
            'drawdown_risk': 0.20
        }
        action = guidance(probs)
        assert action == "ENTER / ADD"
    
    def test_guidance_hold(self):
        """Moderate prob + moderate risk = HOLD"""
        probs = {
            'outperformance': 0.57,
            'positive_return': 0.65,
            'drawdown_risk': 0.30
        }
        action = guidance(probs)
        assert action == "HOLD"
    
    def test_guidance_reduce(self):
        """High drawdown risk = REDUCE"""
        probs = {
            'outperformance': 0.70,
            'positive_return': 0.75,
            'drawdown_risk': 0.60
        }
        action = guidance(probs)
        assert action == "REDUCE / EXIT"
    
    def test_guidance_avoid(self):
        """Low prob = AVOID"""
        probs = {
            'outperformance': 0.35,
            'positive_return': 0.40,
            'drawdown_risk': 0.50
        }
        action = guidance(probs)
        assert action == "AVOID"


class TestPositionSizing:
    """Test position sizing logic"""
    
    def test_position_size_basic(self):
        """Should calculate position size"""
        pos = position_size(100000, 0.25)
        assert 0 < pos <= 100000
    
    def test_position_size_high_risk(self):
        """Higher risk should reduce position"""
        pos_low_risk = position_size(100000, 0.1)
        pos_high_risk = position_size(100000, 0.5)
        assert pos_low_risk > pos_high_risk
    
    def test_position_size_negative_capital(self):
        """Negative capital should raise error"""
        with pytest.raises(AnalysisError):
            position_size(-100000, 0.25)


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
