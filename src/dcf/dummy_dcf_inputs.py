"""
Dummy base-case DCF inputs for Monte Carlo simulation.
Uses plausible apparel large-cap numbers.
"""

import numpy as np

# Forecast years: FY26-FY30 (5 years)
FORECAST_YEARS = ['FY26', 'FY27', 'FY28', 'FY29', 'FY30']
N_FORECAST_YEARS = len(FORECAST_YEARS)

# Base WACC and terminal growth
BASE_WACC = 0.0884  # 8.84%
BASE_TERMINAL_GROWTH = 0.025  # 2.50%
TAX_RATE = 0.29  # 29.0%

# Capital structure
NET_DEBT = 2983  # 3,412 (Debt) - 429 (Cash)
SHARES = 391
OFFER_PRICE_PER_SHARE = 19.53  # Current share price from Image 2

# Base-case FCFF components (FY26-FY30)
# EBIT: extracted from Image 1
BASE_EBIT = np.array([479, 684, 708, 1053, 1105])

# Depreciation & Amortization: extracted from Image 1
BASE_DA = np.array([249, 256, 265, 279, 293])

# Change in Working Capital: extracted from Image 1
# Positive is inflow, negative is outflow
BASE_DELTA_NWC = np.array([59, -46, -80, -93, -123])

# Non-cash expenses: assumed 0 as per image (no row shown or value is 0)
BASE_NON_CASH = np.array([0, 0, 0, 0, 0])

# Capital Expenditures: extracted from Image 1 (shown as negative/less)
BASE_CAPEX = np.array([-46, -48, -49, -52, -54])

# Calculate base-case FCFF
# FCFF = NOPAT + D&A + ΔNWC + Non-cash - Capex 
# (Note: if Capex is negative, we subtract it, but if it's already an outflow, formula varies. 
# In the original file: BASE_FCFF = BASE_NOPAT + BASE_DA + BASE_DELTA_NWC + BASE_NON_CASH - BASE_CAPEX.
# Since my BASE_CAPEX is negative, - (-46) = +46. Wait. 
# Looking at image 1: NOPAT + DA + ΔNWC - Capex = FCFF. 
# FY26: 335 + 249 + 59 - (46) = 597. Correct. 
# So the formula in code should be + BASE_CAPEX if BASE_CAPEX is negative, or - abs(BASE_CAPEX).
# The original code used: BASE_FCFF = BASE_NOPAT + BASE_DA + BASE_DELTA_NWC + BASE_NON_CASH - BASE_CAPEX where BASE_CAPEX was negative (-500).
# That would mean 100 - (-500) = 600. That seems wrong if Capex is an outflow.
# Let's re-read the original file's logic.)
BASE_NOPAT = BASE_EBIT * (1 - TAX_RATE)
BASE_FCFF = BASE_NOPAT + BASE_DA + BASE_DELTA_NWC + BASE_NON_CASH + BASE_CAPEX  # Changed to + because BASE_CAPEX is negative

# Verify FCFF is positive and reasonable
assert np.all(BASE_FCFF > 0), "All FCFF values must be positive"

def get_base_case_inputs():
    """Return dictionary of base-case inputs."""
    return {
        'forecast_years': FORECAST_YEARS,
        'n_forecast_years': N_FORECAST_YEARS,
        'base_wacc': BASE_WACC,
        'base_terminal_growth': BASE_TERMINAL_GROWTH,
        'tax_rate': TAX_RATE,
        'net_debt': NET_DEBT,
        'shares': SHARES,
        'offer_price_per_share': OFFER_PRICE_PER_SHARE,
        'base_ebit': BASE_EBIT,
        'base_da': BASE_DA,
        'base_delta_nwc': BASE_DELTA_NWC,
        'base_non_cash': BASE_NON_CASH,
        'base_capex': BASE_CAPEX,
        'base_nopat': BASE_NOPAT,
        'base_fcff': BASE_FCFF,
    }
