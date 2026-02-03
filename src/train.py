"""
Training and evaluation placeholders. No fitting executed yet.
Baseline: Panel Ridge / Lasso; optional Gradient Boosting.
"""


def train_model(panel_path, model_type="ridge"):
    """
    Train baseline (Ridge/Lasso) or optional GB on panel.
    No fitting yet; placeholder for later implementation.

    Parameters
    ----------
    panel_path : str
        Path to data/processed/panel_monthly.parquet
    model_type : str
        "ridge", "lasso", or "gb" (if available)

    Returns
    -------
    object
        Fitted model (stub: return None until implemented).
    """
    pass  # TODO: load panel, time-series split, fit Panel Ridge/Lasso or GB


def evaluate_model(model, X, y):
    """
    Compute validation metrics: MAE, RMSE, directional accuracy (YoY sign).
    No execution yet; placeholder.

    Parameters
    ----------
    model : object
        Fitted model (or None for stub)
    X : array or DataFrame
        Features
    y : array
        Target (e.g. search_yoy)

    Returns
    -------
    dict
        {"mae": ..., "rmse": ..., "directional_accuracy": ...}
    """
    pass  # TODO: predict, then MAE, RMSE, mean(sign(pred)==sign(y))
