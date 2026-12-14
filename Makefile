# Makefile for the Penguin Species Classification analysis
#
# Run everything inside the container, from the root of the repository:
#   docker compose run --rm analysis-env make all     # run the whole analysis
#   docker compose run --rm analysis-env make clean   # delete everything it made
#   docker compose run --rm analysis-env make test    # run the tests
#
# Our Dockerfile does not put /opt/venv/bin on the PATH, so every Python and
# Quarto command starts with `uv run` to use the project's uv environment.

# Pinned to a fixed commit (not `main`) so the same data is downloaded every time
DATA_URL = https://raw.githubusercontent.com/allisonhorst/palmerpenguins/8957207b78d6ccd1b4654a9dd9c9041b657478ab/inst/extdata/penguins.csv

REPORT = analysis/penguin-species-classification

# Targets that are names for a group of steps, not files
.PHONY: all clean publish test

# all: run the whole analysis from top to bottom, ending with publishing the report
all: publish

# 1. Download the raw data
data/raw/penguins.csv: scripts/download_data.py src/download_data.py
	uv run python scripts/download_data.py \
		--url $(DATA_URL) \
		--write-to data/raw

# 2. Validate the raw data, clean it and split it into training and test sets.
#    One run makes all five files, so they are one grouped target (&:).
data/processed/penguins_cleaned.csv \
data/processed/penguins_train.csv \
data/processed/penguins_test.csv \
results/validation/raw_data_validation.html \
results/validation/train_correlation_validation.html &: data/raw/penguins.csv scripts/validate_split_data.py src/check_file_format.py
	uv run python scripts/validate_split_data.py \
		--raw-data data/raw/penguins.csv \
		--data-to data/processed \
		--validation-to results/validation \
		--seed 522

# 3. Exploratory data analysis on the training data: summary table and box plots
results/tables/summary_stats.csv \
results/figures/flipper_length_boxplot.png \
results/figures/body_mass_boxplot.png &: data/processed/penguins_train.csv scripts/eda.py src/create_boxplot.py
	uv run python scripts/eda.py \
		--training-data data/processed/penguins_train.csv \
		--figure-to results/figures \
		--summary-stats-to results/tables

# 4. Train the flipper length and body mass logistic regression models
results/models/flipper_model.pkl \
results/models/mass_model.pkl &: data/processed/penguins_train.csv scripts/train_models.py src/fit_single_feature_model.py
	uv run python scripts/train_models.py \
		--training-data data/processed/penguins_train.csv \
		--model-to results/models
		
# 5. Evaluate both models on the test set: predictions, comparison table, confusion matrices
results/tables/penguin_predictions.csv \
results/tables/model_comparison.csv \
results/figures/confusion_matrices.png &: data/processed/penguins_test.csv \
		results/models/flipper_model.pkl results/models/mass_model.pkl scripts/evaluate_models.py
	uv run python scripts/evaluate_models.py \
		--test-data data/processed/penguins_test.csv \
		--models-from results/models \
		--figure-to results/figures \
		--table-to results/tables

# 6. Render the report to HTML and PDF. It depends on the .qmd and on every
#    figure and table that the report shows.
$(REPORT).html $(REPORT).pdf &: $(REPORT).qmd _quarto.yml \
		analysis/references.bib data/raw/penguins.csv \
		results/tables/summary_stats.csv \
		results/tables/model_comparison.csv \
		results/figures/flipper_length_boxplot.png \
		results/figures/body_mass_boxplot.png \
		results/figures/confusion_matrices.png
	uv run quarto render $(REPORT).qmd

# publish: copy the rendered report to docs/ for GitHub Pages.
# Only runs again when the rendered report has changed.
publish: docs/index.html

docs/index.html: $(REPORT).html
	mkdir -p docs
	cp $(REPORT).html docs/index.html
	touch docs/.nojekyll

# test: run the tests for the functions in src/
test:
	uv run python -m pytest

# clean: delete everything the pipeline made, so `make all` starts fresh.
# docs/ is kept: GitHub Pages serves the report from it, and `make all` replaces it.
clean:
	rm -f data/raw/penguins.csv
	rm -f data/processed/*.csv
	rm -f results/validation/*.html
	rm -f results/tables/*.csv
	rm -f results/figures/*.png
	rm -f results/models/*.pkl
	rm -f $(REPORT).html $(REPORT).pdf