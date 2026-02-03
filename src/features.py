"""
Pure feature-engineering functions. No side effects.
Backward-looking windows only to avoid leakage.
"""


def to_monthly(df, date_col, value_col):
    """
    Aggregate to monthly (e.g. mean) per (date_month, group).
    Weekly data -> monthly using mean per spec.

    Parameters
    ----------
    df : DataFrame
        Input with date_col and value_col
    date_col : str
        Datetime or date column
    value_col : str
        Value to aggregate

    Returns
    -------
    DataFrame
        One row per month (and group if present).
    """
    pass  # TODO: resample / groupby month, mean


def yoy_growth(series, period=12):
    """
    Year-over-year growth (e.g. (x_t - x_{t-12}) / x_{t-12}).

    Parameters
    ----------
    series : array-like
        Time series
    period : int
        Lag period (default 12 for monthly YoY)

    Returns
    -------
    array-like
        YoY growth; same length, leading NaNs where lag unavailable.
    """
    pass  # TODO: pct_change(period) or equivalent


def momentum(series, window):
    """
    Momentum over window (e.g. level change or return over window).

    Parameters
    ----------
    series : array-like
        Time series
    window : int
        Lookback window

    Returns
    -------
    array-like
        Momentum feature.
    """
    pass  # TODO: diff(window) or pct_change(window)


def acceleration(series, window):
    """
    Acceleration: change in momentum (e.g. second difference or change in momentum).

    Parameters
    ----------
    series : array-like
        Time series
    window : int
        Window for underlying momentum

    Returns
    -------
    array-like
        Acceleration feature.
    """
    pass  # TODO: diff of momentum, or similar


def rolling_vol(series, window):
    """
    Rolling volatility (e.g. std of returns or level over window).

    Parameters
    ----------
    series : array-like
        Time series
    window : int
        Lookback window

    Returns
    -------
    array-like
        Rolling volatility.
    """
    pass  # TODO: rolling(window).std() or equivalent


def compute_search_share(df, date_col, brand_col, value_col):
    """
    Search share within date: each brand's share of total search index per date.

    Parameters
    ----------
    df : DataFrame
        Panel with date_col, brand_col, value_col
    date_col : str
        Date/month column
    brand_col : str
        Brand identifier
    value_col : str
        Search index (or other numerator)

    Returns
    -------
    DataFrame or Series
        Search share per (date, brand).
    """
    pass  # TODO: groupby date_col, transform sum; share = value / total


def add_seasonality(df, date_col):
    """
    Add seasonality: month integer and/or Fourier terms (sin_12, cos_12).
    See context.md Open Items: decide month vs Fourier.

    Parameters
    ----------
    df : DataFrame
        Must have date_col parseable as datetime
    date_col : str
        Date column name

    Returns
    -------
    DataFrame
        df with added column(s): month and/or sin_12, cos_12.
    """
    pass  # TODO: extract month; optionally sin(2*pi*month/12), cos(...)
