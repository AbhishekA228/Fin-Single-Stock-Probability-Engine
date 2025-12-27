// ===== NIFTY 50 STOCKS DATABASE =====
const NIFTY_50_STOCKS = [
    { symbol: 'RELIANCE', name: 'Reliance Industries' },
    { symbol: 'TCS', name: 'Tata Consultancy Services' },
    { symbol: 'INFY', name: 'Infosys Limited' },
    { symbol: 'HDFC', name: 'HDFC Bank Limited' },
    { symbol: 'LT', name: 'Larsen & Toubro' },
    { symbol: 'WIPRO', name: 'Wipro Limited' },
    { symbol: 'MARUTI', name: 'Maruti Suzuki India' },
    { symbol: 'ASIANPAINT', name: 'Asian Paints' },
    { symbol: 'BAJAJFINSV', name: 'Bajaj Finserv' },
    { symbol: 'JSWSTEEL', name: 'JSW Steel' },
    { symbol: 'HINDUNILVR', name: 'Hindustan Unilever' },
    { symbol: 'SUNPHARMA', name: 'Sun Pharmaceutical' },
    { symbol: 'ITC', name: 'ITC Limited' },
    { symbol: 'KOTAKBANK', name: 'Kotak Mahindra Bank' },
    { symbol: 'AXISBANK', name: 'Axis Bank' },
    { symbol: 'BHARTIARTL', name: 'Bharti Airtel' },
    { symbol: 'ULTRACEMCO', name: 'UltraTech Cement' },
    { symbol: 'SBILIFE', name: 'SBI Life Insurance' },
    { symbol: 'HCLTECH', name: 'HCL Technologies' },
    { symbol: 'SBIN', name: 'State Bank of India' },
    { symbol: 'NESTLEIND', name: 'Nestle India' },
    { symbol: 'ICICIBANK', name: 'ICICI Bank' },
    { symbol: 'DMART', name: 'Avenue Supermarts' },
    { symbol: 'INDIGO', name: 'IndiGo' },
    { symbol: 'BPCL', name: 'Bharat Petroleum' },
    { symbol: 'TITAN', name: 'Titan Company' },
    { symbol: 'EICHERMOT', name: 'Eicher Motors' },
    { symbol: 'GAIL', name: 'GAIL (India)' },
    { symbol: 'IOC', name: 'Indian Oil Corporation' },
    { symbol: 'POWERGRID', name: 'Power Grid Corporation' },
    { symbol: 'DLF', name: 'DLF Limited' },
    { symbol: 'HEROMOTOCO', name: 'Hero MotoCorp' },
    { symbol: 'M&M', name: 'Mahindra & Mahindra' },
    { symbol: 'ADANIGREEN', name: 'Adani Green Energy' },
    { symbol: 'ADITYA', name: 'Aditya Birla Fashion' },
    { symbol: 'BERGEPAINT', name: 'Berger Paints India' },
    { symbol: 'BOSCHLTD', name: 'Bosch Limited' },
    { symbol: 'CDSL', name: 'CDSL' },
    { symbol: 'CHOLAFIN', name: 'Cholamandalam Investment' },
    { symbol: 'COLPAL', name: 'Colgate-Palmolive' },
    { symbol: 'DABUR', name: 'Dabur India' },
    { symbol: 'ESCORTS', name: 'Escorts Kubota' },
    { symbol: 'EXIDEIND', name: 'Exide Industries' },
    { symbol: 'GODREJIND', name: 'Godrej Industries' },
    { symbol: 'HAVELLS', name: 'Havells India' },
    { symbol: 'HINDALCO', name: 'Hindalco Industries' },
    { symbol: 'INDUSTOWER', name: 'Indus Towers' },
    { symbol: 'INFRATEL', name: 'Infratel Limited' },
    { symbol: 'KPITTECH', name: 'KPIT Technologies' },
    { symbol: 'MINDTREE', name: 'Mindtree Limited' },
];

// Popular stocks for quick access
const POPULAR_STOCKS = ['INFY', 'TCS', 'RELIANCE', 'HDFC', 'WIPRO'];

// ===== STATE MANAGEMENT =====
let currentStock = null;
let isLoading = false;

// ===== INITIALIZATION =====
document.addEventListener('DOMContentLoaded', () => {
    initializeStocks();
    setupEventListeners();
});

function initializeStocks() {
    // Populate datalist
    const datalist = document.getElementById('stocks-datalist');
    datalist.innerHTML = '';
    NIFTY_50_STOCKS.forEach(stock => {
        const option = document.createElement('option');
        option.value = stock.symbol;
        option.textContent = `${stock.symbol} - ${stock.name}`;
        datalist.appendChild(option);
    });

    // Populate popular stocks grid
    const popularGrid = document.getElementById('popular-stocks-grid');
    popularGrid.innerHTML = '';
    POPULAR_STOCKS.forEach(symbol => {
        const stock = NIFTY_50_STOCKS.find(s => s.symbol === symbol);
        if (stock) {
            const chip = document.createElement('button');
            chip.className = 'stock-chip';
            chip.textContent = stock.symbol;
            chip.onclick = (e) => {
                e.preventDefault();
                selectStock(stock.symbol);
            };
            popularGrid.appendChild(chip);
        }
    });
}

function setupEventListeners() {
    // Tab navigation
    const navButtons = document.querySelectorAll('.nav-btn');
    navButtons.forEach(btn => {
        btn.addEventListener('click', (e) => {
            const tabName = btn.getAttribute('data-tab');
            switchTab(tabName);
        });
    });

    // Input field
    const tickerInput = document.getElementById('ticker-input');
    tickerInput.addEventListener('keypress', (e) => {
        if (e.key === 'Enter') {
            e.preventDefault();
            analyzeStock();
        }
    });

    // Analyze button
    const analyzeBtn = document.getElementById('analyze-btn');
    analyzeBtn.addEventListener('click', analyzeStock);

    // Compare button
    const compareBtn = document.getElementById('compare-btn');
    compareBtn.addEventListener('click', compareStocks);
}

// ===== TAB SWITCHING =====
function switchTab(tabName) {
    // Hide all tabs
    const tabs = document.querySelectorAll('.tab-content');
    tabs.forEach(tab => tab.classList.remove('active'));

    // Remove active class from buttons
    const navBtns = document.querySelectorAll('.nav-btn');
    navBtns.forEach(btn => btn.classList.remove('active'));

    // Show selected tab
    document.getElementById(`${tabName}-tab`).classList.add('active');
    
    // Add active class to clicked button
    document.querySelector(`[data-tab="${tabName}"]`).classList.add('active');
}

// ===== STOCK SELECTION =====
function selectStock(symbol) {
    const input = document.getElementById('ticker-input');
    const stock = NIFTY_50_STOCKS.find(s => s.symbol === symbol);
    
    if (stock) {
        input.value = stock.symbol;
        currentStock = stock;
        input.focus();
        // Auto-trigger analysis
        setTimeout(() => analyzeStock(), 100);
    }
}

// ===== ANALYSIS FUNCTION =====
async function analyzeStock() {
    const ticker = document.getElementById('ticker-input').value.trim().toUpperCase();

    if (!ticker) {
        showError('Please select a valid stock');
        return;
    }

    // Validate stock exists in NIFTY 50
    const stock = NIFTY_50_STOCKS.find(s => s.symbol === ticker);
    if (!stock) {
        showError(`Stock "${ticker}" not found in NIFTY 50 list`);
        return;
    }

    showLoading();
    isLoading = true;

    try {
        const response = await fetch('/api/analyze', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({ ticker: ticker })
        });

        if (!response.ok) {
            const errorData = await response.json().catch(() => ({}));
            throw new Error(errorData.detail || `Server error: ${response.status}`);
        }

        const data = await response.json();
        displayResults(data, stock);
    } catch (error) {
        console.error('Analysis error:', error);
        showError(`Failed to analyze ${ticker}: ${error.message}`);
    } finally {
        isLoading = false;
    }
}

// ===== DISPLAY RESULTS =====
function displayResults(data, stock) {
    // Update header
    document.getElementById('stock-display-name').textContent = `${stock.symbol} - ${stock.name}`;
    document.getElementById('analysis-date').textContent = `Analysis Date: ${new Date().toLocaleDateString()}`;

    // Extract data from API response
    const analysis = data.analysis || {};
    const scores = analysis.feature_scores || {};
    const probs = analysis.probabilities || {};
    const guidance = analysis.guidance || {};

    // Calculate upside/downside from probabilities
    const upside = (probs.outperformance_probability || 0) * 100;
    const downside = (probs.drawdown_risk || 0) * 100;
    
    // Determine risk level
    let riskLevel = 'Medium';
    if (downside > 66) riskLevel = 'Very High';
    else if (downside > 50) riskLevel = 'High';
    else if (downside > 33) riskLevel = 'Medium';
    else riskLevel = 'Low';

    document.getElementById('upside-value').textContent = `${upside.toFixed(1)}%`;
    document.getElementById('upside-bar').style.width = `${Math.min(upside, 100)}%`;

    document.getElementById('downside-value').textContent = `${downside.toFixed(1)}%`;
    document.getElementById('downside-bar').style.width = `${Math.min(downside, 100)}%`;

    document.getElementById('risk-label').textContent = riskLevel;
    
    // Update risk indicator dots
    const riskIndicator = document.getElementById('risk-indicator');
    const riskLevels = { 'Low': 1, 'Medium': 2, 'High': 3, 'Very High': 4 };
    const riskValue = riskLevels[riskLevel] || 2;
    riskIndicator.innerHTML = '';
    for (let i = 0; i < 4; i++) {
        const dot = document.createElement('div');
        dot.className = 'risk-dot' + (i < riskValue ? ' active' : '');
        riskIndicator.appendChild(dot);
    }

    // Update recommendation based on guidance action
    let recommendation = guidance.action || 'HOLD';
    recommendation = recommendation.toUpperCase();
    
    const recCard = document.getElementById('recommendation-card');
    recCard.className = 'recommendation-card ' + recommendation.toLowerCase();
    
    let recIcon = '📊';
    let recText = 'Neutral outlook - maintain current position or await better clarity.';
    
    if (recommendation === 'BUY') {
        recIcon = '📈';
        recText = 'Positive outlook - the stock shows good upside potential. Consider buying on dips.';
    } else if (recommendation === 'SELL') {
        recIcon = '📉';
        recText = 'Negative outlook - downside risks are elevated. Consider reducing exposure.';
    } else if (recommendation === 'HOLD') {
        recIcon = '⏸️';
        recText = 'Neutral outlook - maintain current position or await better clarity.';
    }
    
    document.getElementById('rec-icon').textContent = recIcon;
    document.getElementById('rec-title').textContent = recommendation;
    document.getElementById('rec-text').textContent = recText;

    // Update breakdown metrics from feature scores
    const metrics = {
        'val': (scores.valuation || 0) * 100,
        'growth': (scores.earnings || 0) * 100,
        'momentum': (scores.relative_strength || 0) * 100,
        'strength': (scores.institutional || 0) * 100,
        'quality': ((scores.valuation || 0) + (scores.earnings || 0)) / 2 * 100,
        'confidence': (probs.confidence_level || 0.7) * 100
    };

    Object.keys(metrics).forEach(key => {
        const value = metrics[key];
        const fill = document.getElementById(`${key}-fill`);
        const percent = document.getElementById(`${key}-percent`);
        if (fill && percent) {
            fill.style.width = `${Math.min(value, 100)}%`;
            percent.textContent = `${value.toFixed(0)}%`;
        }
    });

    // Hide loading and error, show results
    document.getElementById('loading-container').style.display = 'none';
    document.getElementById('error-container').style.display = 'none';
    document.getElementById('results-section').style.display = 'block';

    // Scroll to results
    setTimeout(() => {
        document.getElementById('results-section').scrollIntoView({ behavior: 'smooth', block: 'start' });
    }, 100);
}

// ===== COMPARISON FUNCTION =====
async function compareStocks() {
    const input = document.getElementById('compare-input').value.trim();
    
    if (!input) {
        showCompareError('Please enter stock symbols');
        return;
    }

    const symbols = input.split(',').map(s => s.trim().toUpperCase()).filter(s => s);
    
    if (symbols.length < 2) {
        showCompareError('Please enter at least 2 stock symbols');
        return;
    }

    if (symbols.length > 5) {
        showCompareError('Maximum 5 stocks can be compared');
        return;
    }

    // Validate all stocks exist
    const invalidStocks = symbols.filter(s => !NIFTY_50_STOCKS.find(x => x.symbol === s));
    if (invalidStocks.length > 0) {
        showCompareError(`Stock(s) not found: ${invalidStocks.join(', ')}`);
        return;
    }

    document.getElementById('compare-loading').style.display = 'flex';
    document.getElementById('compare-results').style.display = 'none';
    document.getElementById('compare-error').style.display = 'none';

    try {
        const response = await fetch('/api/compare', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({ tickers: symbols })
        });

        if (!response.ok) {
            const errorData = await response.json().catch(() => ({}));
            throw new Error(errorData.detail || `Server error: ${response.status}`);
        }

        const data = await response.json();
        displayComparison(data, symbols);
    } catch (error) {
        console.error('Comparison error:', error);
        showCompareError(`Failed to compare stocks: ${error.message}`);
    } finally {
        document.getElementById('compare-loading').style.display = 'none';
    }
}

function displayComparison(data, symbols) {
    const tbody = document.getElementById('comparison-body');
    tbody.innerHTML = '';

    const results = data.results || {};
    
    symbols.forEach(ticker => {
        const analysis = results[ticker] || {};
        const stock = NIFTY_50_STOCKS.find(s => s.symbol === ticker);
        
        // Extract data from analysis
        const analysisData = analysis.analysis || {};
        const probs = analysisData.probabilities || {};
        const guidance = analysisData.guidance || {};
        const upside = (probs.outperformance_probability || 0) * 100;
        const downside = (probs.drawdown_risk || 0) * 100;
        
        // Determine risk level
        let riskLevel = 'Medium';
        if (downside > 66) riskLevel = 'Very High';
        else if (downside > 50) riskLevel = 'High';
        else if (downside > 33) riskLevel = 'Medium';
        else riskLevel = 'Low';
        
        const recommendation = (guidance.action || 'HOLD').toUpperCase();

        const row = document.createElement('tr');
        row.innerHTML = `
            <td><strong>${ticker}</strong><br><span style="font-size: 0.85rem; color: #6b7280;">${stock?.name || ''}</span></td>
            <td>${upside.toFixed(1)}%</td>
            <td>${riskLevel}</td>
            <td><strong>${recommendation}</strong></td>
        `;
        tbody.appendChild(row);
    });

    document.getElementById('compare-results').style.display = 'block';
    document.getElementById('compare-error').style.display = 'none';
}

// ===== UI HELPER FUNCTIONS =====
function showLoading() {
    document.getElementById('loading-container').style.display = 'flex';
    document.getElementById('results-section').style.display = 'none';
    document.getElementById('error-container').style.display = 'none';
}

function showError(message) {
    document.getElementById('error-message').textContent = message;
    document.getElementById('error-container').style.display = 'flex';
    document.getElementById('results-section').style.display = 'none';
    document.getElementById('loading-container').style.display = 'none';
}

function closeError() {
    document.getElementById('error-container').style.display = 'none';
}

function closeResults() {
    document.getElementById('results-section').style.display = 'none';
    document.getElementById('ticker-input').value = '';
    document.getElementById('ticker-input').focus();
}

function newAnalysis() {
    closeResults();
}

function showCompareError(message) {
    document.getElementById('compare-error-msg').textContent = message;
    document.getElementById('compare-error').style.display = 'flex';
    document.getElementById('compare-results').style.display = 'none';
}

// ===== KEYBOARD SHORTCUTS =====
document.addEventListener('keydown', (e) => {
    // Ctrl/Cmd + K to focus search
    if ((e.ctrlKey || e.metaKey) && e.key === 'k') {
        e.preventDefault();
        document.getElementById('ticker-input').focus();
    }
});
