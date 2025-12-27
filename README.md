HOW TO RUN:
pip install -r requirements.txt
uvicorn api.main:app --reload

Then open:
http://127.0.0.1:8000/docs

# INFY-PROBE

**INFY-PROBE** is a probability-based, long-horizon decision intelligence engine
designed for institutional-style single-stock investing.

The system focuses on estimating **decision-relevant probabilities**
rather than predicting prices, enabling disciplined capital allocation
and risk-controlled exposure across market regimes.

---

## 🎯 Core Objective

- Estimate probabilities of:
  - Relative outperformance vs NIFTY 50
  - Positive medium-term returns
  - Adverse drawdowns
- Guide **Enter / Hold / Reduce / Avoid** decisions
- Preserve capital across regimes
- Remain interpretable, auditable, and robust

---

## 🧠 Design Philosophy

- Markets are probabilistic, not deterministic
- Accuracy is secondary to expectancy & drawdown control
- Capital preservation > trade frequency
- Explainability is mandatory

---

## 🏗️ System Architecture
infy_probe/
│
├── config/ # Global system settings
├── data/ # Market & fundamental data ingestion
├── features/ # Interpretable feature engineering
├── probability/ # Probability estimation & calibration
├── decision/ # Guidance & position sizing logic
├── api/ # FastAPI backend for UI integration


---

## 📊 Feature Categories

- Earnings momentum
- Valuation context vs history
- Relative strength vs benchmark
- Volatility & drawdown risk
- Institutional participation (indirect)

---

## 🧮 Probability Engine

- Rule-weighted probability aggregation
- Regime-aware calibration
- Confidence capping to prevent overfitting

---

## 🧭 Output

The system produces:
- Probability estimates
- Actionable guidance
- Suggested position sizing
- Transparent feature contributions

---

## ⚠️ What This Is NOT

- Not a price prediction model
- Not a high-frequency system
- Not a black-box AI
- Not optimized for trade frequency

---

## 🚀 Future Extensions

- Walk-forward backtesting
- Bayesian probability updating
- Thesis invalidation tracking
- Interactive decision simulator UI

---

## 📌 Disclaimer

This project is for educational and research purposes.
It does not constitute financial advice.

