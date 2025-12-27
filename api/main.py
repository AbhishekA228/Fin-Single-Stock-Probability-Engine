from fastapi import FastAPI
from api.models import AnalyzeResponse

from config.settings import TICKER, BENCHMARK
from data.market_data import get_aligned_market_data
from data.fundamentals import get_fundamentals

from features.earnings import earnings_momentum
from features.valuation import valuation_score
from features.relative_strength import relative_strength_score
from features.risk import drawdown_risk
from features.institutional import institutional_signal

from probability.engine import compute_probabilities
from probability.calibration import calibrate_probabilities

from decision.logic import guidance
from decision.sizing import position_size

app = FastAPI(title="INFY-PROBE", docs_url="/docs", redoc_url="/redoc")

@app.get("/analyze", response_model=AnalyzeResponse)
def analyze(capital: float = 100000):
    # 1️⃣ Market + fundamentals
    data = get_aligned_market_data(TICKER, BENCHMARK)
    fundamentals = get_fundamentals(TICKER)

    # 2️⃣ Feature scores
    scores = {
        "earnings": earnings_momentum(fundamentals["financials"]),
        "valuation": valuation_score(fundamentals["info"]),
        "relative_strength": relative_strength_score(data),
        "risk": drawdown_risk(data["Close"]),
        "institutional": institutional_signal(fundamentals["info"])
    }

    # 3️⃣ Probabilities
    raw_probs = compute_probabilities(scores)
    probs = calibrate_probabilities(raw_probs)

    # 4️⃣ Guidance + sizing
    action = guidance(probs)
    suggested_position = position_size(capital, probs["drawdown_risk"])

    return {
        "scores": scores,
        "probabilities": probs,
        "guidance": action,
        "suggested_position_size": suggested_position
    }


