"""
CLI entrypoint for Monte Carlo DCF simulation.
"""

import numpy as np
import pandas as pd
import os
from src.dcf.dummy_dcf_inputs import get_base_case_inputs
from src.dcf.mc_dcf import compute_base_case_dcf, run_monte_carlo
from src.dcf.plots import (
    plot_histogram_value_per_share,
    plot_heatmap_wacc_g,
    plot_correlation_matrix,
    plot_tornado_diagram
)


def main():
    """Main entrypoint."""
    print("=" * 60)
    print("Monte Carlo DCF Simulation")
    print("=" * 60)
    
    # Ensure outputs directory exists
    os.makedirs('outputs', exist_ok=True)
    
    # Load inputs
    inputs = get_base_case_inputs()
    print("\n1. Loading base-case inputs...")
    print(f"   Base WACC: {inputs['base_wacc']:.1%}")
    print(f"   Terminal Growth: {inputs['base_terminal_growth']:.1%}")
    print(f"   Net Debt: ${inputs['net_debt']:,.0f}")
    print(f"   Shares: {inputs['shares']:,}")
    print(f"   Offer Price: ${inputs['offer_price_per_share']:.2f}")
    
    # Run deterministic base-case DCF
    print("\n2. Computing base-case DCF valuation...")
    base_result = compute_base_case_dcf()
    print(f"   Base-case Value per Share: ${base_result['value_per_share']:.2f}")
    print(f"   Base-case Equity Value: ${base_result['equity_value']:,.0f}")
    print(f"   Base-case Enterprise Value: ${base_result['ev']:,.0f}")
    
    # Run Monte Carlo simulation
    print("\n3. Running Monte Carlo simulation (10,000 iterations)...")
    mc_results = run_monte_carlo(n_sims=10000, use_correlation=True, 
                                 correlation=-0.2, seed=42)
    print("   Simulation complete!")
    
    # Compute summary statistics
    print("\n4. Computing summary statistics...")
    value_per_share = mc_results['value_per_share']
    
    summary_stats = {
        'mean': np.mean(value_per_share),
        'median': np.median(value_per_share),
        'std': np.std(value_per_share),
        'P10': np.percentile(value_per_share, 10),
        'P25': np.percentile(value_per_share, 25),
        'P75': np.percentile(value_per_share, 75),
        'P90': np.percentile(value_per_share, 90),
        'prob_below_offer': np.mean(value_per_share < inputs['offer_price_per_share']),
    }
    
    # Create summary DataFrame
    summary_df = pd.DataFrame({
        'Statistic': ['Mean', 'Median', 'Std Dev', 'P10', 'P25', 'P75', 'P90', 
                     'P(Value < Offer)'],
        'Value': [
            summary_stats['mean'],
            summary_stats['median'],
            summary_stats['std'],
            summary_stats['P10'],
            summary_stats['P25'],
            summary_stats['P75'],
            summary_stats['P90'],
            summary_stats['prob_below_offer'],
        ]
    })
    
    # Format values appropriately
    summary_df['Value'] = summary_df['Value'].astype(object)
    summary_df.loc[:6, 'Value'] = summary_df.loc[:6, 'Value'].apply(lambda x: f'${x:.2f}')
    summary_df.loc[7, 'Value'] = f"{summary_stats['prob_below_offer']:.1%}"
    
    # Save summary CSV
    summary_path = 'outputs/valuation_summary.csv'
    summary_df.to_csv(summary_path, index=False)
    print(f"   Summary saved to {summary_path}")
    
    # Save raw simulated values for Excel charting
    raw_data_path = 'outputs/simulated_values.csv'
    pd.DataFrame({'Simulated Value per Share': value_per_share}).to_csv(raw_data_path, index=False)
    print(f"   Raw simulation data saved to {raw_data_path}")
    
    # Print summary
    print("\n   Summary Statistics:")
    print(summary_df.to_string(index=False))
    
    # Generate plots
    print("\n5. Generating plots...")
    
    # Histogram
    plot_histogram_value_per_share(
        value_per_share,
        inputs['offer_price_per_share'],
        'outputs/hist_value_per_share.png'
    )
    print("   ✓ Histogram saved")
    
    # Heatmap
    plot_heatmap_wacc_g(
        inputs['base_fcff'],
        inputs['net_debt'],
        inputs['shares'],
        'outputs/heatmap_wacc_g.png'
    )
    print("   ✓ Heatmap saved")
    
    # Correlation matrix
    corr_matrix = np.array([[1.0, -0.2], [-0.2, 1.0]])
    plot_correlation_matrix(
        corr_matrix,
        ['WACC', 'EBIT Multiplier'],
        'outputs/corr_matrix.png'
    )
    print("   ✓ Correlation matrix saved")
    
    # Tornado diagram
    plot_tornado_diagram(mc_results, 'outputs/tornado.png')
    print("   ✓ Tornado diagram saved")
    
    print("\n" + "=" * 60)
    print("Simulation complete! Check outputs/ directory for results.")
    print("=" * 60)


if __name__ == '__main__':
    main()
