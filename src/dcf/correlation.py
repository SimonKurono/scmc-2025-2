"""
Correlation handling using Cholesky decomposition.
"""

import numpy as np


def cholesky_decomposition(cov_matrix):
    """
    Compute Cholesky decomposition of a covariance/correlation matrix.
    
    Parameters:
    -----------
    cov_matrix : np.ndarray
        Positive semi-definite matrix (2x2 for our use case)
        
    Returns:
    --------
    np.ndarray
        Lower triangular Cholesky factor L such that L @ L.T = cov_matrix
    """
    return np.linalg.cholesky(cov_matrix)


def generate_correlated_samples(n_sims, means, stds, correlation_matrix, seed=None):
    """
    Generate correlated samples from normal distributions.
    
    Parameters:
    -----------
    n_sims : int
        Number of simulations
    means : np.ndarray
        Mean values for each variable
    stds : np.ndarray
        Standard deviations for each variable
    correlation_matrix : np.ndarray
        Correlation matrix (must be positive semi-definite)
    seed : int, optional
        Random seed for reproducibility
        
    Returns:
    --------
    np.ndarray
        Array of shape (n_sims, n_vars) with correlated samples
    """
    if seed is not None:
        np.random.seed(seed)
    
    n_vars = len(means)
    
    # Convert correlation matrix to covariance matrix
    cov_matrix = np.outer(stds, stds) * correlation_matrix
    
    # Cholesky decomposition
    L = cholesky_decomposition(cov_matrix)
    
    # Generate independent standard normals
    independent = np.random.randn(n_sims, n_vars)
    
    # Transform to correlated normals
    correlated = independent @ L.T
    
    # Add means
    samples = correlated + means
    
    return samples


def normal_cdf(x):
    """
    Standard normal CDF approximation.
    
    Uses Abramowitz and Stegun approximation (accurate to ~7 decimal places).
    
    Parameters:
    -----------
    x : float or np.ndarray
        Standard normal variate
        
    Returns:
    --------
    float or np.ndarray
        CDF value(s)
    """
    # Abramowitz and Stegun approximation
    sign = np.sign(x)
    x = np.abs(x)
    
    # Constants
    a1, a2, a3, a4, a5 = 0.254829592, -0.284496736, 1.421413741, -1.453152027, 1.061405429
    p = 0.3275911
    
    # Approximation
    t = 1.0 / (1.0 + p * x)
    y = 1.0 - (((((a5 * t + a4) * t) + a3) * t + a2) * t + a1) * t * np.exp(-x * x)
    
    return 0.5 * (1.0 + sign * y)


def apply_correlation_to_triangular(normal_shocks, low, mode, high):
    """
    Map correlated normal shocks to triangular distribution via inverse CDF.
    
    This allows us to introduce correlation between WACC (normal) and 
    EBIT multiplier (triangular) by:
    1. Generating correlated normal shocks
    2. Mapping one shock to triangular via inverse CDF
    
    Parameters:
    -----------
    normal_shocks : np.ndarray
        Standard normal shocks (n_sims, 2)
    low : float
        Lower bound of triangular
    mode : float
        Mode of triangular
    high : float
        Upper bound of triangular
        
    Returns:
    --------
    np.ndarray
        Triangular samples derived from normal shocks
    """
    # Use standard normal CDF to get uniform [0,1]
    uniform_samples = normal_cdf(normal_shocks[:, 1])
    
    # Map uniform to triangular via inverse CDF
    c = (mode - low) / (high - low)
    
    def inv_triangular(u_val):
        if u_val < c:
            return low + np.sqrt(u_val * (high - low) * (mode - low))
        else:
            return high - np.sqrt((1 - u_val) * (high - low) * (high - mode))
    
    triangular_samples = np.array([inv_triangular(u) for u in uniform_samples])
    
    return triangular_samples
