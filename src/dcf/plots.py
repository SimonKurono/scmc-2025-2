"""
Plotting functions for Monte Carlo DCF results.
"""

import numpy as np
import matplotlib.pyplot as plt
import pandas as pd


def spearmanr(x, y):
    """
    Compute Spearman rank correlation coefficient.
    
    Parameters:
    -----------
    x : np.ndarray
        First variable
    y : np.ndarray
        Second variable
        
    Returns:
    --------
    float
        Spearman correlation coefficient
    """
    # Convert to ranks
    rank_x = np.argsort(np.argsort(x))
    rank_y = np.argsort(np.argsort(y))
    
    # Compute Pearson correlation on ranks
    mean_x = np.mean(rank_x)
    mean_y = np.mean(rank_y)
    
    numerator = np.sum((rank_x - mean_x) * (rank_y - mean_y))
    denominator = np.sqrt(np.sum((rank_x - mean_x)**2) * np.sum((rank_y - mean_y)**2))
    
    if denominator == 0:
        return 0.0
    
    return numerator / denominator


def plot_histogram_value_per_share(value_per_share, offer_price, output_path):
    """
    Plot histogram of value per share with vertical line at offer price.
    
    Parameters:
    -----------
    value_per_share : np.ndarray
        Array of value per share results
    offer_price : float
        Offer price per share threshold
    output_path : str
        Path to save the plot
    """
    plt.figure(figsize=(10, 6))
    plt.hist(value_per_share, bins=50, edgecolor='black', alpha=0.7)
    plt.axvline(offer_price, color='r', linestyle='--', linewidth=2, 
                label=f'Offer Price: ${offer_price:.2f}')
    plt.xlabel('Value per Share ($)', fontsize=12)
    plt.ylabel('Frequency', fontsize=12)
    plt.title('Distribution of Value per Share (Monte Carlo)', fontsize=14, fontweight='bold')
    plt.legend()
    plt.grid(alpha=0.3)
    plt.tight_layout()
    plt.savefig(output_path, dpi=150)
    plt.close()


def plot_heatmap_wacc_g(base_fcff, net_debt, shares, output_path):
    """
    Plot deterministic sensitivity heatmap: WACC × terminal growth.
    
    Parameters:
    -----------
    base_fcff : np.ndarray
        Base-case FCFF path
    net_debt : float
        Net debt
    shares : int
        Number of shares
    output_path : str
        Path to save the plot
    """
    from src.dcf.mc_dcf import compute_dcf_valuation
    
    # Create grid
    wacc_range = np.linspace(0.06, 0.13, 20)
    g_range = np.linspace(0.005, 0.05, 20)
    
    # Compute value per share for each combination
    value_grid = np.zeros((len(g_range), len(wacc_range)))
    
    for i, g in enumerate(g_range):
        for j, wacc in enumerate(wacc_range):
            result = compute_dcf_valuation(
                fcff=base_fcff,
                wacc=wacc,
                terminal_growth=g,
                net_debt=net_debt,
                shares=shares
            )
            value_grid[i, j] = result['value_per_share']
    
    # Plot heatmap
    plt.figure(figsize=(10, 8))
    im = plt.imshow(value_grid, aspect='auto', origin='lower', cmap='RdYlGn')
    plt.colorbar(im, label='Value per Share ($)')
    
    # Set ticks
    n_ticks = 5
    wacc_ticks = np.linspace(0, len(wacc_range)-1, n_ticks).astype(int)
    g_ticks = np.linspace(0, len(g_range)-1, n_ticks).astype(int)
    
    plt.xticks(wacc_ticks, [f'{wacc_range[i]:.1%}' for i in wacc_ticks])
    plt.yticks(g_ticks, [f'{g_range[i]:.1%}' for i in g_ticks])
    
    plt.xlabel('WACC', fontsize=12)
    plt.ylabel('Terminal Growth Rate (g)', fontsize=12)
    plt.title('Sensitivity: Value per Share vs WACC × Terminal Growth', 
              fontsize=14, fontweight='bold')
    plt.tight_layout()
    plt.savefig(output_path, dpi=150)
    plt.close()


def plot_correlation_matrix(correlation_matrix, labels, output_path):
    """
    Plot correlation matrix heatmap.
    
    Parameters:
    -----------
    correlation_matrix : np.ndarray
        Correlation matrix
    labels : list
        Variable labels
    output_path : str
        Path to save the plot
    """
    plt.figure(figsize=(8, 6))
    im = plt.imshow(correlation_matrix, cmap='coolwarm', vmin=-1, vmax=1, aspect='auto')
    plt.colorbar(im, label='Correlation')
    
    # Add text annotations
    for i in range(len(labels)):
        for j in range(len(labels)):
            text = plt.text(j, i, f'{correlation_matrix[i, j]:.2f}',
                          ha="center", va="center", color="black", fontweight='bold')
    
    plt.xticks(range(len(labels)), labels)
    plt.yticks(range(len(labels)), labels)
    plt.title('Correlation Matrix', fontsize=14, fontweight='bold')
    plt.tight_layout()
    plt.savefig(output_path, dpi=150)
    plt.close()


def plot_tornado_diagram(mc_results, output_path):
    """
    Plot tornado diagram showing rank correlation/sensitivity.
    
    Parameters:
    -----------
    mc_results : dict
        Monte Carlo results dictionary
    output_path : str
        Path to save the plot
    """
    value_per_share = mc_results['value_per_share']
    wacc_samples = mc_results['wacc_samples']
    growth_samples = mc_results['growth_samples']
    multiplier_samples = mc_results['multiplier_samples']
    
    # Compute Spearman rank correlations
    corr_wacc = spearmanr(wacc_samples, value_per_share)
    corr_growth = spearmanr(growth_samples, value_per_share)
    corr_multiplier = spearmanr(multiplier_samples, value_per_share)
    
    # Prepare data for plotting
    variables = ['WACC', 'Terminal Growth', 'EBIT Multiplier']
    correlations = [abs(corr_wacc), abs(corr_growth), abs(corr_multiplier)]
    signs = [np.sign(corr_wacc), np.sign(corr_growth), np.sign(corr_multiplier)]
    
    # Sort by absolute correlation
    sorted_indices = np.argsort(correlations)[::-1]
    variables_sorted = [variables[i] for i in sorted_indices]
    correlations_sorted = [correlations[i] for i in sorted_indices]
    signs_sorted = [signs[i] for i in sorted_indices]
    
    # Plot
    colors = ['red' if s < 0 else 'green' for s in signs_sorted]
    plt.figure(figsize=(8, 6))
    bars = plt.barh(range(len(variables_sorted)), correlations_sorted, color=colors, alpha=0.7)
    plt.yticks(range(len(variables_sorted)), variables_sorted)
    plt.xlabel('Absolute Rank Correlation with Value per Share', fontsize=12)
    plt.title('Tornado Diagram: Input Sensitivity', fontsize=14, fontweight='bold')
    plt.grid(axis='x', alpha=0.3)
    
    # Add value labels
    for i, (bar, corr) in enumerate(zip(bars, correlations_sorted)):
        plt.text(corr, i, f' {corr:.3f}', va='center', fontweight='bold')
    
    plt.tight_layout()
    plt.savefig(output_path, dpi=150)
    plt.close()
