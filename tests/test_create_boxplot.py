import pytest
import pandas as pd
import altair as alt

from src.create_boxplot import create_boxplot


# Test input data
penguin_data = pd.DataFrame({
    "species": ["Adelie", "Adelie", "Gentoo", "Gentoo"],
    "flipper_length_mm": [180, 190, 210, 220],
    "body_mass_g": [3500, 3800, 5000, 5500],
})

one_species_data = pd.DataFrame({
    "species": ["Adelie", "Adelie"],
    "flipper_length_mm": [180, 190],
})

invalid_data = {
    "species": ["Adelie", "Gentoo"],
    "flipper_length_mm": [180, 210],
}


# Normal cases: create_boxplot should return an Altair
# boxplot with the correct fields, labels, color and title.
def test_create_boxplot_success():

    # Normal case 1: flipper length
    flipper_chart = create_boxplot(
        penguin_data,
        x="species:N",
        y="flipper_length_mm:Q",
        color="species:N",
        title="Flipper Length by Species",
        xlabel="Penguin Species",
        ylabel="Flipper Length (mm)",
    )

    assert isinstance(flipper_chart, alt.Chart)

    spec = flipper_chart.to_dict()

    assert spec["mark"]["type"] == "boxplot"
    assert spec["encoding"]["x"]["field"] == "flipper_length_mm"
    assert spec["encoding"]["y"]["field"] == "species"
    assert spec["encoding"]["color"]["field"] == "species"
    assert spec["encoding"]["x"]["title"] == "Flipper Length (mm)"
    assert spec["encoding"]["y"]["title"] == "Penguin Species"
    assert spec["title"] == "Flipper Length by Species"
    assert spec["encoding"]["x"]["scale"]["zero"] is False

    # Normal case 2: body mass
    mass_chart = create_boxplot(
        penguin_data,
        x="species:N",
        y="body_mass_g:Q",
        color="species:N",
        title="Body Mass by Species",
        xlabel="Penguin Species",
        ylabel="Body Mass (g)",
    )

    assert isinstance(mass_chart, alt.Chart)

    spec = mass_chart.to_dict()

    assert spec["mark"]["type"] == "boxplot"
    assert spec["encoding"]["x"]["field"] == "body_mass_g"
    assert spec["encoding"]["y"]["field"] == "species"
    assert spec["encoding"]["color"]["field"] == "species"
    assert spec["encoding"]["x"]["title"] == "Body Mass (g)"
    assert spec["encoding"]["y"]["title"] == "Penguin Species"
    assert spec["title"] == "Body Mass by Species"
    assert spec["encoding"]["x"]["scale"]["zero"] is False


# Edge case: create_boxplot should work when the
# input DataFrame contains only one species.
def test_create_boxplot_edge():

    chart = create_boxplot(
        one_species_data,
        x="species:N",
        y="flipper_length_mm:Q",
        color="species:N",
        title="Flipper Length for One Species",
        xlabel="Penguin Species",
        ylabel="Flipper Length (mm)",
    )

    assert isinstance(chart, alt.Chart)
    assert chart.to_dict()["mark"]["type"] == "boxplot"
    assert chart.data.equals(one_species_data)
    assert chart.data["species"].nunique() == 1


# Error case: create_boxplot should raise a TypeError
# when the input data is not a pandas DataFrame.
def test_create_boxplot_errors():

    with pytest.raises(TypeError):
        create_boxplot(
            invalid_data,
            x="species:N",
            y="flipper_length_mm:Q",
            color="species:N",
            title="Invalid Data",
            xlabel="Penguin Species",
            ylabel="Flipper Length (mm)",
        )