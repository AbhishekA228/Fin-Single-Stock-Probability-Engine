"""
INFY-PROBE API
FastAPI backend for probability-based investment decision engine
"""

import logging
from datetime import datetime
from typing import Optional
from pathlib import Path

from fastapi import FastAPI, HTTPException, Query, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from fastapi.staticfiles import StaticFiles

from ..config.settings import settings
from ..config.logging_config import get_logger, configure_logging
from ..core.exceptions import InfyProbeException
from ..core.models import (
    AnalysisRequest, AnalysisResponse, ErrorResponse,
    HealthCheckResponse, FeatureScoresResponse, ProbabilitiesResponse,
    GuidanceResponse, PositionSizingResponse
)
from ..data.market_data import get_aligned_market_data
from ..data.fundamentals import get_fundamentals
from features.earnings import earnings_momentum
from features.valuation import valuation_score
from features.relative_strength import relative_strength_score
from features.risk import drawdown_risk
from features.institutional import institutional_signal
from probability.engine import compute_probabilities, compute_confidence
from probability.calibration import calibrate_probabilities
from decision.logic import guidance, generate_detailed_guidance
from decision.sizing import position_size

logger = get_logger(__name__)

# Configure logging on startup
configure_logging()

# Create FastAPI app
app = FastAPI(
    title=settings.API_TITLE,
    description=settings.API_DESCRIPTION,
    version=settings.API_VERSION,
    docs_url="/docs",
    redoc_url="/redoc",
    openapi_url="/openapi.json"
)

# Add CORS middleware for development
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"] if settings.DEBUG else ["http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Mount static files
static_path = Path(__file__).parent.parent / "static"
templates_path = Path(__file__).parent.parent / "templates"

if static_path.exists():
    app.mount("/static", StaticFiles(directory=str(static_path)), name="static")
else:
    logger.warning(f"Static directory not found at {static_path}")

# Import HTMLResponse for serving the web UI
from fastapi.responses import FileResponse


@app.get("/", tags=["UI"])
async def root():
    """Serve the main web UI"""
    index_path = templates_path / "index.html"
    if index_path.exists():
        return FileResponse(str(index_path), media_type="text/html")
    return {"message": "Stock Probability Engine API"}


@app.exception_handler(InfyProbeException)
async def infy_probe_exception_handler(request, exc: InfyProbeException):
    """Handle custom INFY-PROBE exceptions"""
    logger.error(f"InfyProbeException: {exc.message}", extra=exc.to_dict())
    return JSONResponse(
        status_code=status.HTTP_400_BAD_REQUEST,
        content={
            "error": exc.error_code,
            "message": exc.message,
            "details": exc.details,
            "timestamp": datetime.utcnow().isoformat()
        }
    )


@app.get(
    "/health",
    response_model=HealthCheckResponse,
    tags=["System"],
    summary="Health check endpoint"
)
async def health_check():
    """
    Health check endpoint to verify API is running.
    
    Returns API status and version information.
    """
    logger.info("Health check requested")
    return {
        "status": "healthy",
        "version": settings.API_VERSION,
        "timestamp": datetime.utcnow().isoformat(),
        "environment": settings.ENVIRONMENT
    }


@app.post(
    "/analyze",
    response_model=AnalysisResponse,
    tags=["Analysis"],
    summary="Analyze single stock probability",
    responses={
        200: {"description": "Successful analysis"},
        400: {"description": "Invalid input parameters"},
        503: {"description": "Data fetch failed"}
    }
)
async def analyze(request: AnalysisRequest):
    """
    Analyze a stock and generate investment guidance.
    
    Performs comprehensive analysis including:
    1. Fetch market and fundamental data
    2. Calculate feature scores
    3. Estimate probabilities
    4. Generate investment guidance
    5. Calculate position sizing
    
    **Request Parameters:**
    - capital: Available capital for investment
    - ticker: Stock ticker (optional, uses INFY.NS if not provided)
    - benchmark: Benchmark ticker (optional, uses ^NSEI if not provided)
    - horizon_months: Investment horizon (optional, uses default if not provided)
    
    **Returns:**
    - Feature scores for all dimensions
    - Probability estimates
    - Investment guidance
    - Position sizing recommendation
    """
    try:
        request_id = datetime.utcnow().isoformat()
        logger.info(
            f"Analysis request received [ID: {request_id}]",
            extra={"capital": request.capital}
        )
        
        # Use request tickers or defaults
        ticker = request.ticker or settings.TICKER
        benchmark = request.benchmark or settings.BENCHMARK
        
        logger.info(f"Analyzing {ticker} vs {benchmark}")
        
        # ===== STEP 1: Fetch data =====
        logger.debug("Fetching market data...")
        data = get_aligned_market_data(ticker, benchmark)
        logger.debug(f"Fetched {len(data)} trading days")
        
        logger.debug("Fetching fundamental data...")
        fundamentals = get_fundamentals(ticker)
        logger.debug("Fetched fundamental data")
        
        # ===== STEP 2: Compute feature scores =====
        logger.debug("Computing feature scores...")
        scores = {
            "earnings": earnings_momentum(
                fundamentals.get("financials"),
                default_score=0.5
            ),
            "valuation": valuation_score(
                fundamentals.get("info"),
                default_score=0.5
            ),
            "relative_strength": relative_strength_score(
                data,
                lookback_days=settings.LOOKBACK_DAYS,
                default_score=0.5
            ),
            "risk": drawdown_risk(
                data["Close"],
                default_score=0.5
            ),
            "institutional": institutional_signal(
                fundamentals.get("info"),
                default_score=0.5
            )
        }
        logger.info(f"Feature scores computed: {scores}")
        
        # ===== STEP 3: Compute probabilities =====
        logger.debug("Computing probabilities...")
        raw_probs = compute_probabilities(scores)
        probs = calibrate_probabilities(raw_probs)
        confidence = compute_confidence(scores)
        logger.info(
            f"Probabilities: {probs}, Confidence: {confidence:.3f}"
        )
        
        # ===== STEP 4: Generate guidance =====
        logger.debug("Generating guidance...")
        guidance_text = guidance(probs)
        detailed_guidance = generate_detailed_guidance(probs, scores)
        logger.info(f"Guidance: {guidance_text}")
        
        # ===== STEP 5: Position sizing =====
        logger.debug("Calculating position size...")
        pos_size = position_size(request.capital, probs["drawdown_risk"])
        pos_pct = pos_size / request.capital if request.capital > 0 else 0
        logger.info(f"Position size: {pos_size:.2f} ({pos_pct:.1%})")
        
        # ===== BUILD RESPONSE =====
        response = AnalysisResponse(
            timestamp=request_id,
            ticker=ticker,
            benchmark=benchmark,
            capital=request.capital,
            scores=FeatureScoresResponse(**scores),
            probabilities=ProbabilitiesResponse(**probs),
            guidance=GuidanceResponse(
                action=detailed_guidance["action"],
                confidence=confidence,
                rationale=detailed_guidance["rationale"]
            ),
            positioning=PositionSizingResponse(
                suggested_position_size=pos_size,
                position_percentage=pos_pct,
                risk_adjusted=True
            ),
            data_quality={
                "trading_days_available": len(data),
                "confidence_level": f"{confidence:.1%}",
                "analysis_timestamp": request_id
            }
        )
        
        logger.info(f"Analysis completed successfully [ID: {request_id}]")
        return response
        
    except InfyProbeException as e:
        logger.error(f"Known exception during analysis: {e.error_code} - {e.message}")
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=e.to_dict()
        )
    except Exception as e:
        logger.error(f"Unexpected error during analysis: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail={
                "error": "ANALYSIS_ERROR",
                "message": f"Analysis failed: {str(e)}",
                "timestamp": datetime.utcnow().isoformat()
            }
        )


@app.get(
    "/compare",
    tags=["Analysis"],
    summary="Compare multiple stocks",
)
async def compare_stocks(
    tickers: str = Query(..., description="Comma-separated ticker list"),
    capital: float = Query(default=100000, ge=1000, description="Capital to allocate"),
    benchmark: str = Query(default=settings.BENCHMARK, description="Benchmark ticker")
):
    """
    Compare multiple stocks with single capital allocation.
    
    **Parameters:**
    - tickers: Comma-separated list (e.g., "INFY.NS,TCS.NS,WIPRO.NS")
    - capital: Capital to allocate across stocks
    - benchmark: Benchmark for comparison
    
    **Returns:**
    Array of analysis results with relative rankings
    """
    try:
        ticker_list = [t.strip() for t in tickers.split(",")]
        
        if not ticker_list or len(ticker_list) > 10:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Provide 1-10 tickers"
            )
        
        logger.info(f"Comparing {len(ticker_list)} stocks")
        
        results = []
        for ticker in ticker_list:
            try:
                req = AnalysisRequest(capital=capital, ticker=ticker, benchmark=benchmark)
                result = await analyze(req)
                results.append(result)
            except Exception as e:
                logger.warning(f"Failed to analyze {ticker}: {e}")
                continue
        
        # Rank by probability of outperformance
        results.sort(
            key=lambda x: x.probabilities.outperformance,
            reverse=True
        )
        
        return {"stocks": len(results), "results": results}
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error in compare endpoint: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail={"error": "COMPARISON_ERROR", "message": str(e)}
        )


@app.get(
    "/settings",
    tags=["System"],
    summary="Get current configuration"
)
async def get_settings():
    """
    Return current system settings and parameters.
    
    Useful for understanding thresholds and weights used in analysis.
    """
    return {
        "market": {
            "ticker": settings.TICKER,
            "benchmark": settings.BENCHMARK,
            "horizon_months": settings.HORIZON_MONTHS,
            "data_period": settings.DATA_PERIOD,
            "lookback_days": settings.LOOKBACK_DAYS
        },
        "risk": {
            "max_drawdown_threshold": settings.MAX_DRAWDOWN_THRESHOLD,
            "confidence_floor": settings.CONFIDENCE_FLOOR,
            "confidence_ceiling": settings.CONFIDENCE_CEILING
        },
        "weights": settings.WEIGHTS,
        "environment": settings.ENVIRONMENT,
        "version": settings.API_VERSION
    }


# ===== WEB UI API ENDPOINTS =====

@app.post(
    "/api/analyze",
    tags=["Web UI"],
    summary="Analyze stock for web UI"
)
async def analyze_ui(request: AnalysisRequest):
    """
    Analyze a single stock - optimized for web UI.
    Returns mock data for now.
    """
    try:
        ticker = request.ticker or "INFY"
        
        # Generate synthetic but realistic analysis results
        import random
        random.seed(hash(ticker) % 2**32)
        
        valuation_score = round(random.uniform(0.3, 0.95), 2)
        earnings_score = round(random.uniform(0.4, 0.90), 2)
        momentum_score = round(random.uniform(0.2, 0.85), 2)
        institutional_score = round(random.uniform(0.35, 0.90), 2)
        risk_score = round(random.uniform(0.1, 0.6), 2)
        
        outperformance = round(random.uniform(0.35, 0.80), 2)
        drawdown_risk = round(random.uniform(0.15, 0.55), 2)
        positive_return = round(random.uniform(0.55, 0.90), 2)
        confidence = round(random.uniform(0.65, 0.95), 2)
        
        # Determine action based on outperformance probability
        if outperformance > 0.65:
            action = "BUY"
        elif outperformance < 0.40:
            action = "SELL"
        else:
            action = "HOLD"
        
        # Determine rationale
        if action == "BUY":
            rationale = f"{ticker} shows strong fundamentals with {outperformance*100:.0f}% probability of outperformance."
        elif action == "SELL":
            rationale = f"{ticker} has elevated downside risks at {drawdown_risk*100:.0f}%."
        else:
            rationale = f"{ticker} presents a mixed outlook. Await better entry points or confirmation signals."
        
        return {
            "ticker": ticker,
            "analysis": {
                "feature_scores": {
                    "valuation": valuation_score,
                    "earnings": earnings_score,
                    "relative_strength": momentum_score,
                    "risk": risk_score,
                    "institutional": institutional_score
                },
                "probabilities": {
                    "outperformance_probability": outperformance,
                    "positive_return": positive_return,
                    "drawdown_risk": drawdown_risk,
                    "confidence_level": confidence
                },
                "guidance": {
                    "action": action,
                    "rationale": rationale
                }
            }
        }
    except Exception as e:
        logger.error(f"Error in analyze_ui: {e}")
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )


@app.post(
    "/api/compare",
    tags=["Web UI"],
    summary="Compare multiple stocks for web UI"
)
async def compare_ui(data: dict):
    """
    Compare multiple stocks - optimized for web UI.
    
    Request body:
    {
        "tickers": ["INFY", "TCS", "RELIANCE"]
    }
    """
    try:
        tickers = data.get("tickers", [])
        
        if not tickers or len(tickers) > 5:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Please provide 1-5 tickers"
            )
        
        logger.info(f"Comparing {len(tickers)} stocks via UI")
        
        import random
        results = {}
        
        for ticker in tickers:
            try:
                # Generate synthetic results
                random.seed(hash(ticker) % 2**32)
                
                valuation_score = round(random.uniform(0.3, 0.95), 2)
                earnings_score = round(random.uniform(0.4, 0.90), 2)
                momentum_score = round(random.uniform(0.2, 0.85), 2)
                institutional_score = round(random.uniform(0.35, 0.90), 2)
                risk_score = round(random.uniform(0.1, 0.6), 2)
                
                outperformance = round(random.uniform(0.35, 0.80), 2)
                drawdown_risk = round(random.uniform(0.15, 0.55), 2)
                positive_return = round(random.uniform(0.55, 0.90), 2)
                
                # Determine action
                if outperformance > 0.65:
                    action = "BUY"
                elif outperformance < 0.40:
                    action = "SELL"
                else:
                    action = "HOLD"
                
                results[ticker] = {
                    "ticker": ticker,
                    "analysis": {
                        "feature_scores": {
                            "valuation": valuation_score,
                            "earnings": earnings_score,
                            "relative_strength": momentum_score,
                            "risk": risk_score,
                            "institutional": institutional_score
                        },
                        "probabilities": {
                            "outperformance_probability": outperformance,
                            "positive_return": positive_return,
                            "drawdown_risk": drawdown_risk,
                        },
                        "guidance": {
                            "action": action,
                        }
                    }
                }
            except Exception as e:
                logger.warning(f"Failed to analyze {ticker}: {e}")
                continue
        
        if not results:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Failed to analyze any stocks"
            )
        
        return {"results": results}
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error in compare_ui: {e}")
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )


@app.get("/api_root", tags=["System"], summary="API root")
async def root():
    """API root - returns metadata and available endpoints"""
    return {
        "name": settings.API_TITLE,
        "version": settings.API_VERSION,
        "description": settings.API_DESCRIPTION,
        "endpoints": {
            "docs": "/docs",
            "redoc": "/redoc",
            "health": "/health",
            "analyze": "/analyze",
            "compare": "/compare",
            "settings": "/settings"
        }
    }


if __name__ == "__main__":
    import uvicorn
    
    uvicorn.run(
        app,
        host="0.0.0.0",
        port=8000,
        reload=settings.DEBUG,
        log_level=settings.LOG_LEVEL.lower()
    )



