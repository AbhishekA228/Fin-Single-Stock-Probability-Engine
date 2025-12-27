# Development Guide

## Project Structure

```
Single-Stock-Probability-Engine/
├── api/                    # FastAPI REST endpoints
│   ├── main.py            # Main application and routes
│   └── models.py          # Request/response models
├── config/                # Configuration management
│   ├── settings.py        # Pydantic Settings with env support
│   └── logging_config.py  # Structured logging setup
├── core/                  # Core utilities and types
│   ├── exceptions.py      # Custom exception hierarchy
│   └── models.py          # Type definitions, Pydantic models
├── data/                  # Data ingestion layer
│   ├── market_data.py     # Market data fetching & validation
│   └── fundamentals.py    # Fundamental data fetching
├── features/              # Feature engineering layer
│   ├── earnings.py        # Earnings-related features
│   ├── valuation.py       # Valuation metrics
│   ├── relative_strength.py # Momentum & performance
│   ├── risk.py            # Risk metrics
│   └── institutional.py   # Ownership analysis
├── probability/           # Probability computation
│   ├── engine.py          # Feature aggregation
│   └── calibration.py     # Probability calibration
├── decision/              # Decision logic
│   ├── logic.py           # Guidance generation
│   └── sizing.py          # Position sizing
├── tests/                 # Test suite
│   └── test_core.py       # Core functionality tests
├── logs/                  # Application logs directory
├── .env.example           # Environment template
├── .gitignore            # Git ignore rules
├── Dockerfile            # Container definition
├── docker-compose.yml    # Container orchestration
├── requirements_prod.txt # Production dependencies
├── QUICKSTART.md         # Quick start guide
├── README_NEW.md         # Full documentation
└── system_architecture.txt # Architecture notes
```

## Architecture Layers

### 1. **Data Layer** (`data/`)
- Fetches raw data from external sources (Yahoo Finance)
- Validates data quality
- Handles errors and retries
- Returns clean, aligned data structures

### 2. **Feature Layer** (`features/`)
- Computes interpretable feature scores
- Each feature independently normalized to [0, 1]
- Includes multiple sub-features per category
- Comprehensive error handling and defaults

### 3. **Probability Layer** (`probability/`)
- Aggregates feature scores using weights
- Calibrates raw probabilities to institutional ranges
- Computes confidence from signal alignment
- Returns 3 complementary probabilities

### 4. **Decision Layer** (`decision/`)
- Converts probabilities to actionable guidance
- Implements position sizing logic
- Multiple sizing methods available
- Returns confidence-adjusted recommendations

### 5. **API Layer** (`api/`)
- FastAPI REST endpoints
- Request validation
- Response serialization
- Error handling and logging

## Development Workflow

### 1. Setup Development Environment

```bash
# Create virtual environment
python -m venv venv
source venv/bin/activate  # macOS/Linux
# or
venv\Scripts\activate  # Windows

# Install dependencies
pip install -r requirements_prod.txt

# Install dev tools
pip install pytest pytest-cov black flake8 mypy

# Create .env file
cp .env.example .env
```

### 2. Making Changes

Follow this pattern for any feature development:

1. **Start in `data/`**: If you need new data
2. **Add to `features/`**: Compute new metrics
3. **Update `probability/engine.py`**: Include in aggregation
4. **Adjust `decision/`**: Use new probabilities
5. **Update `api/main.py`**: Expose via API
6. **Add tests**: In `tests/`
7. **Document**: Update README and docstrings

### 3. Code Quality

```bash
# Format code
black .

# Check style
flake8 . --max-line-length=100

# Type checking
mypy . --ignore-missing-imports

# Sort imports
isort .

# Run tests
pytest tests/ -v

# Test coverage
pytest --cov=. --cov-report=html
```

### 4. Testing

```bash
# Run all tests
pytest

# Run specific test file
pytest tests/test_core.py

# Run with verbose output
pytest -v

# Run with coverage
pytest --cov=. --cov-report=html

# Watch mode (requires pytest-watch)
ptw
```

## Adding a New Feature

### Step 1: Create Feature Module

```python
# features/my_feature.py
import logging
from typing import Optional, Dict, Any
import numpy as np
import pandas as pd
from core.exceptions import FeatureComputationError

logger = logging.getLogger(__name__)

def my_feature_score(
    data: Optional[Dict[str, Any]],
    default_score: float = 0.5
) -> float:
    """
    Calculate my new feature score.
    
    Args:
        data: Input data
        default_score: Default if unavailable
        
    Returns:
        Score in [0, 1]
        
    Raises:
        FeatureComputationError: If computation fails
    """
    try:
        if data is None:
            return default_score
        
        # Your logic here
        score = 0.5
        
        logger.debug(f"My feature score: {score:.4f}")
        return float(np.clip(score, 0, 1))
        
    except Exception as e:
        logger.error(f"Error computing feature: {e}")
        raise FeatureComputationError(
            f"Failed to compute feature: {str(e)}",
            feature="my_feature"
        )
```

### Step 2: Update Probability Engine

```python
# In probability/engine.py compute_probabilities()

scores = {
    "earnings": earnings_momentum(...),
    "my_feature": my_feature_score(...),  # Add here
    ...
}
```

### Step 3: Add Configuration

```python
# In config/settings.py

MY_FEATURE_WEIGHT: float = Field(
    default=0.10,
    ge=0.0,
    le=1.0,
    description="Weight for my feature"
)
```

### Step 4: Update API

```python
# In api/models.py - Add to FeatureScoresResponse

class FeatureScoresResponse(BaseModel):
    ...
    my_feature: float = Field(..., ge=0, le=1)

# In core/models.py - Update FeatureScores NamedTuple

class FeatureScores(NamedTuple):
    ...
    my_feature: float
```

### Step 5: Add to API Response

```python
# In api/main.py analyze()

scores = {
    ...
    "my_feature": my_feature_score(data, default=0.5)
}
```

### Step 6: Write Tests

```python
# In tests/test_core.py

def test_my_feature_default():
    score = my_feature_score(None)
    assert score == 0.5

def test_my_feature_valid():
    data = {...}
    score = my_feature_score(data)
    assert 0 <= score <= 1
```

## Best Practices

### 1. Logging
- Use appropriate log levels
- Include context in logs
- Don't log sensitive data

```python
logger.debug("Detailed info for debugging")
logger.info("Important events")
logger.warning("Something unexpected")
logger.error("Something failed", exc_info=True)
```

### 2. Error Handling
- Use custom exceptions
- Provide context in errors
- Always have sensible defaults

```python
try:
    # risky operation
except SpecificError as e:
    logger.error(f"Specific error: {e}")
    raise CustomException(
        message="User-friendly message",
        details={"context": "info"}
    )
except Exception as e:
    logger.error(f"Unexpected error: {e}", exc_info=True)
    raise
```

### 3. Type Hints
- Always use type hints
- Use Optional for nullable types
- Use Union for multiple types

```python
def function(
    param1: str,
    param2: Optional[int] = None,
    param3: Dict[str, float] = None
) -> Dict[str, Any]:
    ...
```

### 4. Docstrings
- Use Google-style docstrings
- Document args, returns, raises
- Include examples

```python
def my_function(param1: str) -> str:
    """
    Brief description.
    
    Longer description if needed.
    
    Args:
        param1: Description of param
        
    Returns:
        Description of return
        
    Raises:
        ValueError: When something is wrong
    """
```

## Deployment

### Local Development
```bash
uvicorn api.main:app --reload
```

### Production
```bash
uvicorn api.main:app --workers 4 --host 0.0.0.0
```

### Docker
```bash
docker-compose up --build
```

## Performance Tips

1. **Cache expensive operations** - Use memoization for repeated calls
2. **Batch data fetches** - Fetch multiple tickers together
3. **Use efficient data structures** - Pandas for tabular data
4. **Profile code** - Use cProfile to find bottlenecks
5. **Optimize API** - Use async where appropriate

## Debugging

### Enable Debug Mode
```env
DEBUG=True
LOG_LEVEL=DEBUG
```

### Common Issues

**Issue**: API crashes on startup
- Check logs in `logs/infy_probe_error.log`
- Verify all imports work: `python -c "import api.main"`

**Issue**: Data fetch fails
- Check ticker symbol format (NSE: INFY.NS)
- Verify internet connection
- Check yfinance is updated: `pip install --upgrade yfinance`

**Issue**: Slow responses
- Check logs for which step is slow
- Profile with: `python -m cProfile -s cumulative api/main.py`

## Version Control

Good commit practices:

```bash
# Feature development
git checkout -b feature/my-feature
git commit -m "Add my feature with detailed description"
git push origin feature/my-feature

# Bug fixes
git checkout -b bugfix/issue-name
git commit -m "Fix: description of issue"

# Hot fixes
git checkout -b hotfix/critical-issue
git commit -m "Hotfix: critical issue"
```

## Release Checklist

- [ ] All tests pass
- [ ] Code coverage > 80%
- [ ] Code quality checks pass (flake8, mypy)
- [ ] README updated
- [ ] Version bumped
- [ ] Changelog updated
- [ ] Docker image builds
- [ ] Manual testing on staging

## Resources

- [FastAPI Docs](https://fastapi.tiangolo.com/)
- [Pydantic Docs](https://docs.pydantic.dev/)
- [Pandas Docs](https://pandas.pydata.org/docs/)
- [Pytest Docs](https://docs.pytest.org/)
- [yfinance Docs](https://github.com/ranaroussi/yfinance)

---

Happy coding! 🚀
