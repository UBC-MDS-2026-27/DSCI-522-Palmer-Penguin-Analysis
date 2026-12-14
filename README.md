# Penguin Species Classification: Flipper Length vs. Body Mass
**Authors:** Yuxue (Jade) Zhu, Maxine Paredes, Hephzibah Adeniji, Abhishek Sharma

## About

In this project, we ask whether flipper length or body mass more accurately classifies penguin species (Adélie, Chinstrap or Gentoo). Using the Palmer Penguins data set (Horst et al., 2020), we built two logistic regression classifiers, each using a single body measurement. On an unseen test set, the flipper length model outperformed the body mass model on every metric (accuracy 0.826 vs. 0.744; macro F1-score 0.701 vs. 0.556). Both models identified Gentoo penguins well but often confused the similarly sized Adélie and Chinstrap penguins. This suggests that a stable structural trait like flipper length captures species differences better than body mass, which varies with a penguin's condition, but that neither measurement alone is enough to reliably distinguish all three species.

## Report

The final rendered report is available online on [GitHub Pages](https://ubc-mds-2026-27.github.io/DSCI-522-Palmer-Penguin-Analysis/), and a static PDF version can also be viewed directly in this repository at [`analysis/penguin-species-classification.pdf`](analysis/penguin-species-classification.pdf).

## Usage

First, make an SSH key if you do not already have one by running `ssh-keygen -t ed25519` and pressing Enter at each question, because without it Docker creates a folder named `~/.ssh/id_ed25519.pub` and SSH into the container fails until you delete that folder and make the key. Next, install [Docker Desktop](https://www.docker.com/products/docker-desktop/), clone this repository, and move into it:

```bash
git clone https://github.com/UBC-MDS-2026-27/DSCI-522-Palmer-Penguin-Analysis.git
cd DSCI-522-Palmer-Penguin-Analysis
```

Download the pre-built container image from Docker Hub:

```bash
docker compose pull
```

### Reproducing the Full Pipeline with `make` (Recommended)

From the root of the repository, run the entire analysis pipeline end-to-end inside the Docker container using the `Makefile`:

```bash
docker compose run --rm analysis-env make all
```

This downloads the raw Palmer Penguins data set into `data/raw/` from a fixed commit of the palmerpenguins repository, so the same version of the data is downloaded every time. It then validates and cleans the data, splits it into training and test sets in `data/processed/`, and saves the data validation reports in `results/validation/`; this step stops with an error if any validation check fails. Next, it creates the summary statistics table and exploratory box plots, trains the flipper length and body mass logistic regression models, and evaluates both models on the test set, saving the figures, tables and models in `results/`. Finally, it renders the report to `analysis/penguin-species-classification.html` and `analysis/penguin-species-classification.pdf`, and publishes the HTML version to `docs/index.html` for GitHub Pages.

`make` only reruns the steps whose input data or scripts have changed since the last run, so running `make all` again after a small change is quick, and running it with nothing changed does nothing.

To remove all generated data, figures, tables, models, validation reports, and rendered report files before running a clean rebuild:

```bash
docker compose run --rm analysis-env make clean
```

This keeps `docs/`, because GitHub Pages serves the report from it, and the next `make all` replaces it.

Because `--rm` is included, the container is removed by itself when each command finishes (if you also use `docker compose up -d`, run `docker compose down` to stop and remove it). Anyone who wants to change the project should follow the instructions in [`CONTRIBUTING.md`](CONTRIBUTING.md).

### Running Individual Pipeline Scripts (Step-by-Step)

If you prefer to run the pipeline one step at a time instead of using `make all`, run the commands below in order from the root of the repository. Each command runs one script inside the container, and the files that each script writes are the files that the next script reads. Each command is written on a single line so that it works in both the macOS Terminal and Windows PowerShell.

1. Download the raw Palmer Penguins data set into `data/raw/`. The URL points to a fixed commit of the palmerpenguins repository rather than its `main` branch, so the same version of the data is downloaded every time:

```bash
docker compose run --rm analysis-env uv run python scripts/download_data.py --url https://raw.githubusercontent.com/allisonhorst/palmerpenguins/8957207b78d6ccd1b4654a9dd9c9041b657478ab/inst/extdata/penguins.csv --write-to data/raw
```

2. Validate and clean the raw data, and split it into training and test sets that are saved in `data/processed/`. The script stops with an error if any data validation check fails, and it saves the validation reports in `results/validation/`:

```bash
docker compose run --rm analysis-env uv run python scripts/validate_split_data.py --raw-data data/raw/penguins.csv --data-to data/processed --validation-to results/validation --seed 522
```

3. Create the summary statistics table and the exploratory box plots from the training data:

```bash
docker compose run --rm analysis-env uv run python scripts/eda.py --training-data data/processed/penguins_train.csv --figure-to results/figures --summary-stats-to results/tables
```

4. Train the flipper length and body mass logistic regression models, which are saved in `results/models/`:

```bash
docker compose run --rm analysis-env uv run python scripts/train_models.py --training-data data/processed/penguins_train.csv --model-to results/models
```

5. Evaluate both models on the test set. This saves the model comparison table, the test set predictions, and the confusion matrix figure in `results/`:

```bash
docker compose run --rm analysis-env uv run python scripts/evaluate_models.py --test-data data/processed/penguins_test.csv --models-from results/models --figure-to results/figures --table-to results/tables
```

6. Render the report. It reads the figures and tables that the scripts saved in `results/`, and writes `analysis/penguin-species-classification.html` and `analysis/penguin-species-classification.pdf`:

```bash
docker compose run --rm analysis-env uv run quarto render
```


## Running the tests

The functions that the scripts use are in `src/`, and their tests are in `tests/`. To run the full `pytest` suite inside the container from the root of the repository:

```bash
docker compose run --rm analysis-env uv run python -m pytest
```

Use `python -m pytest` rather than `uv run pytest`, because `-m` adds the repository root to Python's module search path so `src/` can be imported cleanly.

## Dependencies

All software dependencies are packaged inside the Docker image defined by Dockerfile and docker-compose.yml, which pins exact package versions using pyproject.toml and uv.lock. The analysis uses Python only, so no R packages are needed. To reproduce the analysis locally, you only need Docker Desktop and an active internet connection.

## AI use statement

We used Anthropic's [Claude](https://claude.ai) (Opus 5.5) to help edit the wording of report sections, interpret model evaluation metrics, and troubleshoot Git, uv and Quarto errors. All AI-generated suggestions were reviewed, tested and edited by the authors, who take full responsibility for the content of this repository.

Example prompts:

- "Can you give me an outline for how to write an introduction for the Palmer Penguins data set?"
- "What metric should we use for classification evaluation, and why?"
- "I'm running `git fetch --all` but I don't see my partner's branch. Why could this be?"

## License

The Penguin Species Classification report contained herein is licensed under the [Creative Commons Attribution-NonCommercial-NoDerivatives 4.0 International
(CC BY-NC-ND 4.0) License](LICENSE.md). See [the license file](LICENSE.md) for more information. If re-using/re-mixing please provide attribution and link to this webpage. The software code contained within this repository is licensed under the [MIT](LICENSE.md) license. See [the license file](LICENSE.md) for more information.

The Palmer Penguins data set used in this project is released under the [CC0 1.0 Universal](https://allisonhorst.github.io/palmerpenguins/LICENSE.html) public domain dedication by its creators, Allison Horst, Alison Hill and Kristen Gorman (Horst, Hill, and Gorman 2020).

## References

Bels, V., Le Floch, G., Kirchhoff, F., Rivain, M., Leroy, L., Vallianos, N., Comis, C., Pelle, E., Pfyffer, J., Agnew, P., & Davenport, J. (2026). Terrestrial Locomotion in Extant Marine Tetrapods with Flippers. Biology, 15(20), 1890. https://doi.org/10.3390/biology15201890

Chappell, M. A., Janes, D. N., Shoemaker, V. H., Bucher, T. L., & Maloney, S. K. (1993). Reproductive effort in Adélie penguins. *Behavioral Ecology and Sociobiology*, *33*(3), 173–182. https://doi.org/10.1007/BF00216598

Emmerson, L., Walsh, S., & Southwell, C. (2019). Nonbreeder birds at colonies display qualitatively similar seasonal mass change patterns as breeders. Ecology and Evolution, 9(8), 4637–4650. https://doi.org/10.1002/ece3.5067

Gorman, K. B., Williams, T. D., & Fraser, W. R. (2014). Ecological Sexual Dimorphism and Environmental Variability within a Community of Antarctic Penguins (Genus Pygoscelis). PLOS ONE, 9(3), e90081. https://doi.org/10.1371/journal.pone.0090081

Horst, A. M., Hill, A. P., & Gorman, K. B. (2022). Palmer Archipelago Penguins Data in the palmerpenguins R Package—An Alternative to Anderson’s Irises. The R Journal, 14(1), 244–254. https://doi.org/10.32614/RJ-2022-020

Hosmer, D. W., Jr., Lemeshow, S., & Sturdivant, R. X. (2013). Introduction to the Logistic Regression Model. In Applied Logistic Regression (3rd ed., pp. 1–33). John Wiley & Sons. https://doi.org/10.1002/9781118548387.ch1
