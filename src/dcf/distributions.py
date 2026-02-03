"""
Probability distributions for Monte Carlo simulation variables.
"""

import numpy as np


def sample_wacc(n_sims, base_wacc=0.09, sd=0.01, seed=None):
    """
    Sample WACC from Normal distribution.
    
    Parameters:
    -----------
    n_sims : int
        Number of simulations
    base_wacc : float
        Mean WACC (default 9.0%)
    sd : float
        Standard deviation (default 1.0%)
    seed : int, optional
        Random seed for reproducibility
        
    Returns:
    --------
    np.ndarray
        Array of WACC values clipped to [6%, 13%]
    """
    if seed is not None:
        np.random.seed(seed)
    
    wacc_samples = np.random.normal(base_wacc, sd, n_sims)
    # Clip to [6%, 13%]
    wacc_samples = np.clip(wacc_samples, 0.06, 0.13)
    
    return wacc_samples


def sample_terminal_growth(n_sims, low=0.005, mode=0.02, high=0.03, seed=None):
    """
    Sample terminal growth from Triangular distribution.
    
    Parameters:
    -----------
    n_sims : int
        Number of simulations
    low : float
        Lower bound (default 0.5%)
    mode : float
        Mode (default 2.0%)
    high : float
        Upper bound (default 3.0%)
    seed : int, optional
        Random seed for reproducibility
        
    Returns:
    --------
    np.ndarray
        Array of growth values clipped to [0%, 5%]
    """
    if seed is not None:
        np.random.seed(seed)
    
    # Triangular distribution using inverse CDF method
    u = np.random.uniform(0, 1, n_sims)
    
    # Inverse CDF of triangular distribution
    c = (mode - low) / (high - low)
    
    def inv_triangular(u_val):
        if u_val < c:
            return low + np.sqrt(u_val * (high - low) * (mode - low))
        else:
            return high - np.sqrt((1 - u_val) * (high - low) * (high - mode))
    
    growth_samples = np.array([inv_triangular(u_val) for u_val in u])
    
    # Clip to [0%, 5%]
    growth_samples = np.clip(growth_samples, 0.0, 0.05)
    
    return growth_samples


def sample_ebit_multiplier(n_sims, low=0.85, mode=1.00, high=1.10, seed=None):
    """
    Sample EBIT multiplier from Triangular distribution.
    
    Parameters:
    -----------
    n_sims : int
        Number of simulations
    low : float
        Lower bound (default 0.85)
    mode : float
        Mode (default 1.00)
    high : float
        Upper bound (default 1.10)
    seed : int, optional
        Random seed for reproducibility
        
    Returns:
    --------
    np.ndarray
        Array of EBIT multiplier values
    """
    if seed is not None:
        np.random.seed(seed)
    
    # Triangular distribution using inverse CDF method
    u = np.random.uniform(0, 1, n_sims)
    
    # Inverse CDF of triangular distribution
    c = (mode - low) / (high - low)
    
    def inv_triangular(u_val):
        if u_val < c:
            return low + np.sqrt(u_val * (high - low) * (mode - low))
        else:
            return high - np.sqrt((1 - u_val) * (high - low) * (high - mode))
    
    multiplier_samples = np.array([inv_triangular(u_val) for u_val in u])
    
    return multiplier_samples


def sample_correlated_normal_shocks(n_sims, correlation_matrix, seed=None):
    """
    Generate correlated normal shocks using Cholesky decomposition.
    
    Parameters:
    -----------
    n_sims : int
        Number of simulations
    correlation_matrix : np.ndarray
        2x2 correlation matrix
    seed : int, optional
        Random seed for reproducibility
        
    Returns:
    --------
    np.ndarray
        Array of shape (n_sims, 2) with correlated standard normal shocks
    """
    if seed is not None:
        np.random.seed(seed)
    
    # Generate independent standard normals
    independent_shocks = np.random.randn(n_sims, 2)
    
    # Cholesky decomposition of correlation matrix
    from src.dcf.correlation import cholesky_decomposition
    L = cholesky_decomposition(correlation_matrix)
    
    # Transform to correlated normals
    correlated_shocks = independent_shocks @ L.T
    
    return correlated_shocks
