# INFY-PROBE Quick Start Guide

## Installation (5 minutes)

### Option 1: Local Development

```bash
# Step 1: Create virtual environment
python -m venv venv

# Activate virtual environment
# On Windows:
venv\Scripts\activate
# On macOS/Linux:
source venv/bin/activate

# Step 2: Install dependencies
pip install -r requirements_prod.txt

# Step 3: Configure (optional)
cp .env.example .env
# Edit .env if you want to customize settings

# Step 4: Run the API
uvicorn api.main:app --reload

# Step 5: Open browser
# http://localhost:8000/docs
```

### Option 2: Docker (Recommended for Production)

```bash
# Build and run
docker-compose up --build

# API will be available at http://localhost:8000/docs
```

---

## Basic Usage

### 1. Via Interactive API Docs

1. Open http://localhost:8000/docs
2. Click "Try it out" on the `/analyze` endpoint
3. Enter JSON:
```json
{
  "capital": 100000,
  "ticker": "INFY.NS"
}
```
4. Click "Execute" to see results

### 2. Via cURL

```bash
curl -X POST "http://localhost:8000/analyze" \
  -H "Content-Type: application/json" \
  -d '{
    "capital": 100000,
    "ticker": "INFY.NS",
    "benchmark": "^NSEI"
  }'
```

### 3. Via Python

```python
import requests

response = requests.post(
    "http://localhost:8000/analyze",
    json={
        "capital": 100000,
        "ticker": "INFY.NS"
    }
)

result = response.json()
print(f"Action: {result['guidance']['action']}")
print(f"Position Size: {result['positioning']['suggested_position_size']}")
```

---

## Understanding Results

### Response Structure

```json
{
  "guidance": {
    "action": "ENTER / ADD",        // Investment action
    "confidence": 0.68,             // Confidence in recommendation
    "rationale": "..."              // Explanation
  },
  "probabilities": {
    "outperformance": 0.60,         // Beat NIFTY 50
    "positive_return": 0.72,        // Positive absolute returns
    "drawdown_risk": 0.28           // Risk of significant loss
  },
  "scores": {
    "earnings": 0.65,
    "valuation": 0.55,
    "relative_strength": 0.70,
    "risk": 0.35,
    "institutional": 0.60
  },
  "positioning": {
    "suggested_position_size": 18750.0,  // Amount to invest
    "position_percentage": 0.1875        // As % of capital
  }
}
```

### Decision Guide

| Action | Meaning | What to Do |
|--------|---------|-----------|
| **ENTER / ADD** | Strong conviction | Build position, consider averaging in |
| **HOLD** | Positive but moderate | Maintain current position |
| **REDUCE / EXIT** | Risk elevated | Trim or exit position |
| **AVOID** | Weak signal | Stay out, look for better opportunities |

### Probability Interpretation

- **Outperformance > 60%** = Stock likely to beat NIFTY 50
- **Positive Return > 70%** = High probability of positive returns
- **Drawdown Risk < 30%** = Lower probability of major losses

---

## Configuration

### Default vs Custom Settings

Default settings work well for most use cases, but you can customize:

**Edit `.env` file:**

```env
# Change ticker
TICKER=TCS.NS

# Change benchmark
BENCHMARK=^NSEI

# Adjust feature weights
EARNINGS_WEIGHT=0.40  # Increase emphasis on earnings
```

### Feature Weights

Control importance of each factor:

```
Earnings:              30% (growth momentum)
Relative Strength:    20% (vs benchmark)
Valuation:            20% (price attractiveness)
Risk:                 15% (downside protection)
Institutional:        15% (smart money signal)
```

---

## Common Tasks

### Compare Multiple Stocks

```bash
curl "http://localhost:8000/compare?tickers=INFY.NS,TCS.NS,WIPRO.NS&capital=100000"
```

### Get Current Settings

```bash
curl http://localhost:8000/settings
```

### Health Check

```bash
curl http://localhost:8000/health
```

---

## Troubleshooting

### API won't start

```
Error: Module not found
→ Run: pip install -r requirements_prod.txt
```

### "No price data" error

```
Usually means ticker symbol is wrong.
✓ Use NSE format: INFY.NS (not just INFY)
✓ Check symbol exists on Yahoo Finance
```

### Slow first run

```
First analysis takes longer (data download).
Subsequent analyses are faster (caching).
```

### Port 8000 already in use

```bash
# Use different port
uvicorn api.main:app --port 8001
```

---

## Next Steps

1. **Experiment with different stocks** - See how system responds
2. **Adjust confidence thresholds** - Test different risk levels
3. **Compare recommendations** - See how tickers rank relative to each other
4. **Read detailed docs** - See README_NEW.md for comprehensive info
5. **Integrate with your workflow** - Use API in your applications

---

## Key Concepts

### Probability-Based Thinking
- This system outputs **probabilities**, not prices
- Use these probabilities with your risk management
- Probabilities help with position sizing and confidence

### Calibration
- Probabilities are **calibrated to realistic ranges** (35%-75%)
- No extreme confidence (90%+) - prevents overconfidence
- Based on institutional risk standards

### Multiple Signals
- Combines **5 different factors** for robust analysis
- If signals disagree → lower confidence
- If signals align → higher confidence and conviction

---

## Tips for Best Results

1. **Use 6+ month horizon** - System designed for medium-term
2. **Check when you make decisions** - During market hours better
3. **Don't ignore drawdown risk** - Capital preservation matters
4. **Combine with your research** - System is decision support, not advice
5. **Track outcomes** - Monitor which recommendations work best

---

## Limits & Disclaimers

⚠️ **This system:**
- Does NOT predict prices
- Does NOT guarantee returns
- Does NOT constitute financial advice
- Should be used WITH, not INSTEAD OF, professional advice

**Use at your own risk. Past performance ≠ future results.**

---

For more details, see [README_NEW.md](README_NEW.md)
