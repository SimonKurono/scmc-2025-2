"""
Load raw CSVs only. No external API calls.
Assume files are manually exported and dropped into data/raw/.
"""


def load_google_trends(path):
    """
    Load Google Trends CSV.

    Expected columns: date, brand, search_index.
    Single comparison panel; weekly data to be aggregated to monthly elsewhere.

    Parameters
    ----------
    path : str
        Path to google_trends.csv

    Returns
    -------
    DataFrame
        Raw Google Trends panel (date, brand, search_index).
    """
    pass  # TODO: pandas.read_csv(path), validate columns


def load_macro(path):
    """
    Load Bloomberg macro CSV.

    Expected columns: date, cons_disc_yoy, inflation_yoy.

    Parameters
    ----------
    path : str
        Path to macro.csv

    Returns
    -------
    DataFrame
        Raw macro series (date, cons_disc_yoy, inflation_yoy).
    """
    pass  # TODO: pandas.read_csv(path), validate columns
