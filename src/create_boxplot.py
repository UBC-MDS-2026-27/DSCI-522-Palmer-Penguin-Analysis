import altair as alt
import pandas as pd

def create_boxplot(data, x, y, color=None, title=None, xlabel=None, ylabel=None):
    """Create a horizontal Altair boxplot from a pandas DataFrame.

    Parameters
    ----------
    data : pandas.DataFrame
        DataFrame containing the fields referenced by the encodings.
    x : str
        Altair field definition for the vertical encoding, such as
        ``"species:N"``.
    y : str
        Altair field definition for the horizontal encoding, such as
        ``"flipper_length_mm:Q"``.
    color : str, optional
        Altair field definition for the color encoding. If ``None``, no color
        field is specified.
    title : str, optional
        Title for the chart.
    xlabel : str, optional
        Axis title for the ``x`` field definition.
    ylabel : str, optional
        Axis title for the ``y`` field definition.

    Returns
    -------
    altair.Chart
        An Altair chart with a boxplot mark.

    Raises
    ------
    TypeError
        If ``data`` is not a pandas DataFrame.

    Examples
    --------
    >>> import pandas as pd
    >>> penguins = pd.DataFrame({
    ...     "species": ["Adelie", "Gentoo"],
    ...     "flipper_length_mm": [190, 215],
    ... })
    >>> chart = create_boxplot(
    ...     penguins,
    ...     x="species:N",
    ...     y="flipper_length_mm:Q",
    ...     color="species:N",
    ...     title="Flipper Length by Species",
    ...     xlabel="Penguin Species",
    ...     ylabel="Flipper Length (mm)",
    ... )
    """
    if not isinstance(data, pd.DataFrame):
        raise TypeError("data must be a pandas DataFrame.")

    return (
        alt.Chart(data)
        .mark_boxplot()
        .encode(
            y=alt.Y(x, title=xlabel),
            x=alt.X(y, title=ylabel).scale(zero=False),
            color=color,
        )
        .properties(title=title)
    )