# Monte Carlo DCF Simulation

A Monte Carlo simulation layer built on top of a DCF (Discounted Cash Flow) valuation model. This tool perturbs key valuation inputs (WACC, terminal growth, and EBIT margin) to generate distributions of equity value per share.

## Features

- **DCF Valuation Engine**: Computes enterprise value and equity value using forecasted free cash flows
- **Monte Carlo Simulation**: Simulates 10,000 scenarios with correlated inputs
- **Correlation Handling**: Uses Cholesky decomposition to introduce correlation between WACC and EBIT multiplier
- **ML Brand Growth Model**: XGBoost regression for brand-level revenue growth prediction and strategic classification
- **Comprehensive Outputs**: Generates summary statistics, histograms, sensitivity heatmaps, tornado diagrams, and brand classifications

## Structure

```
.
├── src/
│   ├── __init__.py
│   ├── dcf/                   # Monte Carlo DCF module
│   │   ├── __init__.py
│   │   ├── dummy_dcf_inputs.py    # Base-case inputs and assumptions
│   │   ├── mc_dcf.py              # Core DCF and Monte Carlo logic
│   │   ├── distributions.py       # Probability distributions
│   │   ├── correlation.py         # Cholesky decomposition and correlation
│   │   ├── plots.py               # DCF visualization functions
│   │   └── run.py                 # DCF simulation CLI entrypoint
│   ├── ml/                    # ML brand growth model module
│   │   ├── __init__.py
│   │   ├── brand_growth_model.py  # ML model for brand growth prediction
│   │   ├── plots.py               # ML visualization functions
│   │   └── run_brand_model.py     # Brand model CLI entrypoint
│   ├── run_dcf.py             # Wrapper entrypoint for DCF
│   └── run_ml.py              # Wrapper entrypoint for ML
├── outputs/                   # Generated charts and tables
├── context.md                 # Project documentation and notes
└── README.md                  # This file
```

## Installation

Required dependencies:
- numpy
- pandas
- matplotlib
- xgboost
- scikit-learn
- shap (optional, for SHAP values)

Install with:
```bash
pip install -r requirements.txt
```

## Usage

### Monte Carlo DCF Simulation

Run the DCF simulation:
```bash
python -m src.run_dcf
```

Or directly:
```bash
python -m src.dcf.run
```

This will:
1. Load base-case inputs
2. Compute deterministic DCF valuation
3. Run 10,000 Monte Carlo simulations
4. Generate summary statistics CSV
5. Create visualization charts

### ML Brand Growth Model

Run the brand growth model:
```bash
python -m src.run_ml
```

Or directly:
```bash
python -m src.ml.run_brand_model
```

To use custom data:
```bash
export BRAND_DATA_FILE=path/to/brand_data.csv
python -m src.run_ml
```

This will:
1. Load brand panel data (or use dummy data)
2. Train XGBoost regression model with cross-validation
3. Generate predictions for all brands
4. Classify brands into Core/Monitor/Divest categories
5. Compute SHAP values for interpretability
6. Save predictions and visualizations

## Outputs

All outputs are saved to the `outputs/` directory:

**DCF Simulation Outputs:**
- `valuation_summary.csv`: Summary statistics (mean, median, percentiles, probability)
- `hist_value_per_share.png`: Distribution histogram with offer price threshold
- `heatmap_wacc_g.png`: Sensitivity analysis (WACC × terminal growth)
- `corr_matrix.png`: Correlation matrix visualization
- `tornado.png`: Input sensitivity ranking

**Brand Model Outputs:**
- `brand_predictions.csv`: Ranked brand predictions with classifications
- `brand_feature_importance.csv`: Feature importance rankings
- `brand_shap_values.csv`: SHAP values for model interpretability (if SHAP installed)
- `brand_classification.png`: Bar chart visualization of brand classifications

## Model Assumptions

### Base-Case Inputs
- **Forecast Period**: FY26-FY31 (6 years)
- **Base WACC**: 9.0%
- **Terminal Growth**: 2.0%
- **Tax Rate**: 24%
- **Net Debt**: $6,000
- **Shares Outstanding**: 400
- **Offer Price**: $20/share

### Monte Carlo Distributions
- **WACC**: Normal(mean=9.0%, sd=1.0%) clipped to [6%, 13%]
- **Terminal Growth**: Triangular(low=0.5%, mode=2.0%, high=3.0%) clipped to [0%, 5%]
- **EBIT Multiplier**: Triangular(low=0.85, mode=1.00, high=1.10)

### Correlation
- Weak negative correlation (-0.2) between WACC and EBIT multiplier

## DCF Structure

The model follows a standard DCF framework:

1. **Capital Structure**: Equity and debt components
2. **WACC Calculation**: Cost of equity and cost of debt
3. **Free Cash Flow**: Unlevered FCFF = NOPAT + D&A + ΔNWC - Capex
4. **Valuation**: PV of forecast FCFF + PV of terminal value - Net Debt

## ML Brand Growth Model

The brand growth model is an **independent supporting module** that provides strategic brand classification:

- **Algorithm**: XGBoost regression
- **Target**: Next-year revenue growth rate
- **Features**: Brand, year, revenue, gross margin, Δ inventory, apparel CPI, segment
- **Classification**:
  - **Core**: Predicted growth ≥ 5% (strong forward momentum)
  - **Monitor**: Growth between -2% and 5% (moderate/uncertain)
  - **Divest**: Growth ≤ -2% (declining momentum)

The model is modular and does not interact with the DCF simulation engine.

## License

This project is for educational and analytical purposes.
# scmc-2025-2
