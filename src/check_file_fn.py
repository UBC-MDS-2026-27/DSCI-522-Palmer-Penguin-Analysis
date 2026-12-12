import pandas as pd
from pathlib import Path


def check_file_format(path):
    """Read a CSV file and check first that it is a real multi-column CSV.

    The file must end in .csv (any case), pandas must be able to parse it,
    and it must contain at least two columns. Only one column usually means
    the file uses another delimiter, such as ";" or a tab.

    Parameters
    ----------
    path : str or pathlib.Path
        Path to the data file.

    Returns
    -------
    pandas.DataFrame
        The parsed data.

    Raises
    ------
    ValueError
        If the file does not end in .csv, cannot be parsed as a CSV,
        or parses into fewer than two columns.
    """
    pass