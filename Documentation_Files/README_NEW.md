# INFY-PROBE v1.0

**Probability-based decision intelligence engine** for institutional-style single-stock investing.

A professional, production-grade Python application that estimates decision-relevant probabilities rather than predicting prices, enabling disciplined capital allocation and risk-controlled exposure across market regimes.

---

## 🚀 Quick Start

### Development Setup

```bash
# 1. Clone and navigate to project
cd Single-Stock-Probability-Engine

# 2. Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# 3. Install dependencies
pip install -r requirements_prod.txt

# 4. Create environment file
cp .env.example .env
# Edit .env with your settings if needed

# 5. Run the API
uvicorn api.main:app --reload

# 6. Open in browser
# http://127.0.0.1:8000/docs
```

### Docker Setup (Production)

```bash
# Build and run with Docker Compose
docker-compose up --build

# API will be available at http://localhost:8000/docs
```

---

## 🎯 Core Objective

The system estimates probabilities for:

- **Relative Outperformance** vs NIFTY 50 benchmark
- **Positive Medium-Term Returns** over 6-month horizon
- **Adverse Drawdowns** and capital preservation risks

And provides:
- Actionable **Enter / Hold / Reduce / Avoid** guidance
- **Position sizing** recommendations
- **Confidence levels** on estimates
- Transparent feature contributions

---

## 🧠 Design Philosophy

- ✅ **Markets are probabilistic**, not deterministic
- ✅ **Accuracy is secondary** to expectancy & drawdown control
- ✅ **Capital preservation** > trade frequency
- ✅ **Explainability is mandatory** - no black boxes
- ✅ **Institutional-grade** - built for serious investors

---

## 🏗️ Architecture

```
Single-Stock-Probability-Engine/
├── api/                    # FastAPI application
│   ├── main.py            # API endpoints
│   └── models.py          # Pydantic models
├── config/                # Configuration management
│   ├── settings.py        # Environment-based settings
│   └── logging_config.py  # Structured logging
├── core/                  # Core utilities
│   ├── exceptions.py      # Custom exceptions
│   └── models.py          # Type definitions
├── data/                  # Data ingestion
│   ├── market_data.py     # yfinance integration
│   └── fundamentals.py    # Financial data
├── features/              # Feature engineering
│   ├── earnings.py        # Earnings momentum
│   ├── valuation.py       # Valuation metrics
│   ├── relative_strength.py  # Momentum vs benchmark
│   ├── risk.py            # Drawdown & volatility
│   └── institutional.py   # Ownership analysis
├── probability/           # Probability engine
│   ├── engine.py          # Score aggregation
│   └── calibration.py     # Institutional calibration
├── decision/              # Decision logic
│   ├── logic.py           # Guidance generation
│   └── sizing.py          # Position sizing
├── logs/                  # Application logs
├── Dockerfile             # Container image
├── docker-compose.yml     # Container orchestration
├── requirements_prod.txt  # Production dependencies
└── README.md              # This file
```

---

## 📊 Features

### 1. **Earnings Momentum Analysis**
- Quarterly earnings growth rates
- Earnings stability/volatility
- Recent earnings trends
- Earnings persistence scoring

### 2. **Valuation Assessment**
- P/E ratio analysis with historical context
- Price-to-Book ratio scoring
- PEG ratio (P/E to Growth) analysis
- Multi-metric valuation composite

### 3. **Relative Strength**
- Performance vs NIFTY 50 (6-month lookback)
- Technical momentum (moving average)
- RSI (Relative Strength Index)
- Market beta calculation

### 4. **Risk Management**
- Maximum historical drawdown
- Rolling volatility
- Value-at-Risk (VaR)
- Risk-adjusted return (Sharpe ratio)
- Composite risk scoring

### 5. **Institutional Signals**
- Institutional ownership percentage
- Insider ownership analysis
- Public/retail participation
- Shareholder structure scoring

---

## 🧮 Probability Engine

### Aggregation
- **Weighted average** of feature scores using configurable weights
- **Regime-aware** adjustments (bull/neutral/bear markets)
- **Confidence-based** calibration

### Calibration
- Constrains probabilities to **[35%, 75%]** institutional range
- **No extreme confidence** (90%+) to avoid false precision
- **Adaptive calibration** based on signal consistency

### Output
Three complementary probabilities:
1. **Outperformance**: Stock beats NIFTY 50
2. **Positive Return**: Positive absolute returns
3. **Drawdown Risk**: Probability of significant drawdown

---

## 🧭 Decision Framework

### Guidance Generation

| Condition | Action |
|-----------|--------|
| Outperformance > 65% AND Drawdown Risk < 25% | **ENTER / ADD** |
| Positive Return > 65% AND Drawdown Risk < 35% | **ENTER / ADD** |
| Outperformance > 55% AND Drawdown Risk < 35% | **HOLD** |
| Drawdown Risk > 25% | **REDUCE / EXIT** |
| Outperformance < 40% | **AVOID** |
| Otherwise | **HOLD** |

### Position Sizing

Multiple methods available:
- **Risk-Adjusted**: Base allocation × (1 - drawdown_risk)
- **Kelly Criterion**: Optimal sizing based on probability edge
- **Risk Parity**: Dollar risk = target_risk × capital
- **Dynamic**: Consensus across methods with confidence weighting

---

## 📡 API Endpoints

### Health & System
- `GET /health` - API health check
- `GET /settings` - Current configuration
- `GET /` - API root & metadata

### Analysis
- `POST /analyze` - Analyze single stock
- `GET /compare` - Compare multiple stocks

### Request Example
```bash
curl -X POST "http://localhost:8000/analyze" \
  -H "Content-Type: application/json" \
  -d '{
    "capital": 100000,
    "ticker": "INFY.NS",
    "benchmark": "^NSEI",
    "horizon_months": 6
  }'
```

### Response Example
```json
{
  "timestamp": "2024-01-15T10:30:00",
  "ticker": "INFY.NS",
  "benchmark": "^NSEI",
  "capital": 100000,
  "scores": {
    "earnings": 0.65,
    "valuation": 0.55,
    "relative_strength": 0.70,
    "risk": 0.35,
    "institutional": 0.60
  },
  "probabilities": {
    "outperformance": 0.60,
    "positive_return": 0.72,
    "drawdown_risk": 0.28
  },
  "guidance": {
    "action": "HOLD",
    "confidence": 0.68,
    "rationale": "Moderate outperformance probability | Controlled drawdown risk"
  },
  "positioning": {
    "suggested_position_size": 18750.00,
    "position_percentage": 0.1875,
    "risk_adjusted": true
  },
  "data_quality": {
    "trading_days_available": 2516,
    "confidence_level": "68.0%"
  }
}
```

---

## ⚙️ Configuration

### Environment Variables

Create `.env` file (copy from `.env.example`):

```env
# Market
TICKER=INFY.NS
BENCHMARK=^NSEI
HORIZON_MONTHS=6

# Risk Parameters
MAX_DRAWDOWN_THRESHOLD=0.25
CONFIDENCE_FLOOR=0.35
CONFIDENCE_CEILING=0.75

# Feature Weights (must sum to 1.0)
EARNINGS_WEIGHT=0.30
RELATIVE_STRENGTH_WEIGHT=0.20
VALUATION_WEIGHT=0.20
RISK_WEIGHT=0.15
INSTITUTIONAL_WEIGHT=0.15

# API
LOG_LEVEL=INFO
ENVIRONMENT=development
DEBUG=True
```

---

## 📋 Feature Weights

Default configuration (customizable):

| Feature | Weight | Purpose |
|---------|--------|---------|
| Earnings Momentum | 30% | Growth sustainability |
| Relative Strength | 20% | Benchmark comparison |
| Valuation | 20% | Price attractiveness |
| Risk | 15% | Downside protection |
| Institutional | 15% | Smart money signal |

---

## 🔍 Logging

Comprehensive structured logging to:
- **Console**: Real-time status
- **logs/infy_probe.log**: Full debug trail
- **logs/infy_probe_error.log**: Error isolation
- **Log Level**: Configurable (DEBUG, INFO, WARNING, ERROR)

---

## 🧪 Testing

```bash
# Run all tests
pytest

# With coverage
pytest --cov=. --cov-report=html

# Specific test file
pytest tests/test_api.py -v

# Watch mode
pytest-watch
```

---

## 📦 Deployment

### Production Checklist
- [ ] Copy `.env.example` → `.env` and set production values
- [ ] Set `ENVIRONMENT=production` and `DEBUG=False`
- [ ] Use pinned versions in `requirements_prod.txt`
- [ ] Configure logging appropriately
- [ ] Test with real data before deploying
- [ ] Monitor API health and error logs
- [ ] Set up backup/recovery procedures

### Docker Deployment
```bash
# Build image
docker build -t infy-probe:latest .

# Run container
docker run -p 8000:8000 \
  --env-file .env \
  -v logs:/app/logs \
  infy-probe:latest

# Or with Docker Compose
docker-compose up -d
```

---

## 📚 Data Sources

- **Market Data**: Yahoo Finance (yfinance)
- **Fundamental Data**: Yahoo Finance
- **Benchmark**: NIFTY 50 (^NSEI)
- **Historical Period**: 10 years (configurable)

---

## 🎓 Understanding Outputs

### Probability Interpretation
- **60%+ outperformance**: Positive conviction
- **50-60%**: Marginal edge
- **40-50%**: Weak signal
- **<40%**: Avoid or reduce

### Position Sizing
- **ENTER/ADD (30%)**: Full conviction position
- **HOLD (15%)**: Maintenance level
- **REDUCE/EXIT (5%)**: De-risking
- **AVOID (0%)**: No position

### Confidence Levels
- **>70%**: High alignment across signals
- **50-70%**: Moderate, some disagreement
- **<50%**: Weak signals, use caution

---

## ⚠️ What This Is NOT

- ❌ Not a price prediction model
- ❌ Not a high-frequency trading system
- ❌ Not a black-box AI recommendation
- ❌ Not optimized for trade frequency
- ❌ Not financial advice

This is a **decision support system** for disciplined investing based on probabilities.

---

## 🚀 Future Enhancements

- [ ] Walk-forward backtesting framework
- [ ] Bayesian probability updating from outcomes
- [ ] Thesis invalidation tracking
- [ ] Interactive web UI for decision simulation
- [ ] Real-time data streaming
- [ ] Multi-factor portfolio optimization
- [ ] Risk decomposition analysis
- [ ] Market regime detection
- [ ] ML-based feature importance
- [ ] Distributed backtesting

---

## 📝 License & Disclaimer

**Educational & Research Use Only**

This project is provided for educational and research purposes. It does NOT constitute financial advice. 

Past performance does not guarantee future results. Use at your own risk. Consult professional financial advisors before making investment decisions.

---

## 💬 Contributing

Contributions welcome! Areas of interest:
- Additional feature engineering
- Better probability calibration
- Performance optimizations
- Documentation improvements
- Test coverage expansion

---

## 📞 Support

For issues, questions, or suggestions:
1. Check existing documentation
2. Review code comments and docstrings
3. Check logs for detailed error messages
4. Test with sample data first

---

**Built with** ❤️ for institutional investors who believe in the power of probabilistic thinking.

**Version**: 1.0.0  
**Last Updated**: December 2024
