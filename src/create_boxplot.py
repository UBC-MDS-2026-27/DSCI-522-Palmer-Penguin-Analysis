import altair as alt
import pandas as pd

def create_boxplot(data, x, y, color=None, title=None, xlabel=None, ylabel=None):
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