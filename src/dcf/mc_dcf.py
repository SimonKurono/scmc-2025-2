"""
Monte Carlo DCF valuation engine.
"""

import numpy as np
from src.dcf.dummy_dcf_inputs import get_base_case_inputs
from src.dcf.distributions import sample_wacc, sample_terminal_growth, sample_ebit_multiplier
from src.dcf.correlation import cholesky_decomposition, normal_cdf, apply_correlation_to_triangular


def compute_dcf_valuation(fcff, wacc, terminal_growth, net_debt, shares):
    """
    Compute DCF valuation given FCFF path and discount parameters.
    
    Parameters:
    -----------
    fcff : np.ndarray
        Unlevered free cash flows for forecast years (FY26-FY31)
    wacc : float
        Weighted average cost of capital
    terminal_growth : float
        Terminal growth rate (g)
    net_debt : float
        Net debt
    shares : int
        Number of shares outstanding
        
    Returns:
    --------
    dict
        Dictionary with EV, equity_value, and value_per_share
    """
    n_years = len(fcff)
    
    # PV of forecast FCFF (FY26-FY31)
    years = np.arange(1, n_years + 1)
    pv_fcff = np.sum(fcff / (1 + wacc) ** years)
    
    # Terminal value at end of FY31
    fcff_fy31 = fcff[-1]
    # Safety check: if wacc <= terminal_growth, use a cap
    if wacc <= terminal_growth:
        # Use a conservative multiple (e.g., 10x) as fallback
        terminal_value = fcff_fy31 * 10.0
    else:
        terminal_value = fcff_fy31 * (1 + terminal_growth) / (wacc - terminal_growth)
    
    # PV of terminal value (discount back from end of FY31)
    pv_terminal = terminal_value / (1 + wacc) ** n_years
    
    # Enterprise value
    ev = pv_fcff + pv_terminal
    
    # Equity value
    equity_value = ev - net_debt
    
    # Value per share
    value_per_share = equity_value / shares
    
    return {
        'ev': ev,
        'equity_value': equity_value,
        'value_per_share': value_per_share,
        'pv_fcff': pv_fcff,
        'pv_terminal': pv_terminal,
    }


def compute_base_case_dcf():
    """
    Compute base-case deterministic DCF valuation.
    
    Returns:
    --------
    dict
        Base-case valuation results
    """
    inputs = get_base_case_inputs()
    
    result = compute_dcf_valuation(
        fcff=inputs['base_fcff'],
        wacc=inputs['base_wacc'],
        terminal_growth=inputs['base_terminal_growth'],
        net_debt=inputs['net_debt'],
        shares=inputs['shares']
    )
    
    return result


def run_monte_carlo(n_sims=10000, use_correlation=True, correlation=-0.2, seed=42):
    """
    Run Monte Carlo simulation of DCF valuation.
    
    Parameters:
    -----------
    n_sims : int
        Number of simulations (default 10,000)
    use_correlation : bool
        Whether to apply correlation between WACC and EBIT multiplier
    correlation : float
        Correlation coefficient (default -0.2)
    seed : int
        Random seed for reproducibility
        
    Returns:
    --------
    dict
        Dictionary with:
        - wacc_samples: array of WACC values
        - growth_samples: array of terminal growth values
        - multiplier_samples: array of EBIT multiplier values
        - value_per_share: array of value per share results
        - equity_values: array of equity values
        - ev_values: array of enterprise values
    """
    inputs = get_base_case_inputs()
    
    # Set seed for reproducibility
    np.random.seed(seed)
    
    if use_correlation:
        # Generate correlated normal shocks for WACC and EBIT multiplier
        # Correlation matrix: [[1, rho], [rho, 1]]
        corr_matrix = np.array([[1.0, correlation], [correlation, 1.0]])
        
        # Generate correlated standard normal shocks
        L = cholesky_decomposition(corr_matrix)
        independent_shocks = np.random.randn(n_sims, 2)
        correlated_shocks = independent_shocks @ L.T
        
        # Use first shock for WACC (scale and shift)
        wacc_shocks = correlated_shocks[:, 0]
        wacc_samples = np.clip(
            inputs['base_wacc'] + 0.01 * wacc_shocks,  # sd = 1%
            0.06, 0.13
        )
        
        # Map second shock to EBIT multiplier via triangular inverse CDF
        multiplier_samples = apply_correlation_to_triangular(
            correlated_shocks,
            low=0.85,
            mode=1.00,
            high=1.10
        )
        
    else:
        # Independent sampling
        wacc_samples = sample_wacc(n_sims, inputs['base_wacc'], sd=0.01, seed=None)
        multiplier_samples = sample_ebit_multiplier(
            n_sims, low=0.85, mode=1.00, high=1.10, seed=None
        )
    
    # Terminal growth is independent
    growth_samples = sample_terminal_growth(
        n_sims, low=0.005, mode=0.02, high=0.03, seed=None
    )
    
    # Apply EBIT multiplier to base EBIT path
    base_ebit = inputs['base_ebit']
    base_da = inputs['base_da']
    base_delta_nwc = inputs['base_delta_nwc']
    base_non_cash = inputs['base_non_cash']
    base_capex = inputs['base_capex']
    tax_rate = inputs['tax_rate']
    
    # Initialize results arrays
    value_per_share = np.zeros(n_sims)
    equity_values = np.zeros(n_sims)
    ev_values = np.zeros(n_sims)
    
    # Run simulations
    for i in range(n_sims):
        # Apply multiplier to EBIT
        perturbed_ebit = base_ebit * multiplier_samples[i]
        
        # Recompute FCFF
        nopat = perturbed_ebit * (1 - tax_rate)
        fcff = nopat + base_da + base_delta_nwc + base_non_cash - base_capex
        
        # Compute valuation
        result = compute_dcf_valuation(
            fcff=fcff,
            wacc=wacc_samples[i],
            terminal_growth=growth_samples[i],
            net_debt=inputs['net_debt'],
            shares=inputs['shares']
        )
        
        value_per_share[i] = result['value_per_share']
        equity_values[i] = result['equity_value']
        ev_values[i] = result['ev']
    
    return {
        'wacc_samples': wacc_samples,
        'growth_samples': growth_samples,
        'multiplier_samples': multiplier_samples,
        'value_per_share': value_per_share,
        'equity_values': equity_values,
        'ev_values': ev_values,
    }
