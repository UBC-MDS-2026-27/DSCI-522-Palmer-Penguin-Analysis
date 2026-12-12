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
    if Path(path).suffix.lower() != ".csv":
        raise ValueError(f"Expected a .csv file, got: {path}")
    try:
        df = pd.read_csv(path)
    except Exception as e:
        raise ValueError(f"Could not read {path} as a CSV: {e}") from e
    if df.shape[1] < 2:
        raise ValueError(
            f"{path} parsed into a single column: wrong format or delimiter?"
        )
    return df