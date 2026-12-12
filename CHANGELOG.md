# Changelog

## Fixes from earlier feedback 

-   **TA, Milestone 1:** As mentioned in the Milestone 1 instructions, it is good practice to include information on how people outside the core team can contribute to the project. The current workflow is well explained for contributors with write access but does not address how external contributors without write permission can contribute. ([#137](https://github.com/UBC-MDS-2026-27/DSCI-522-Palmer-Penguin-Analysis/pull/137))

-   **TA, Milestone 1:** The table caption should be placed above the table rather than below it. As a suggestion, since flipper length and body mass have different units and measurement scales, directly comparing their SD values is not appropriate. Consider using a unitless measure of relative variability ([#118](https://github.com/UBC-MDS-2026-27/DSCI-522-Palmer-Penguin-Analysis/pull/118))

-   **Peer Review (`@ptrjk0`):** Aligned validation checks 4 and 8 in `scripts/validate_split_data.py` so `species` allows zero missing values, added an explanation of `zero_division=0` handling for unpredicted classes in the Results section, added UBC Master of Data Science affiliations to all authors in the report YAML header, and added the missing DOI for Chappell et al. (1993) ([#124](https://github.com/UBC-MDS-2026-27/DSCI-522-Palmer-Penguin-Analysis/pull/124))

-   **TA, Milestone 2:** Added troubleshooting instructions to `CONTRIBUTING.md` explaining how to resolve SSH password prompts when connecting to the container and GitHub authentication prompts when pushing from inside the container ([#<M2_PR_NUMBER>](https://github.com/UBC-MDS-2026-27/DSCI-522-Palmer-Penguin-Analysis/pull/<M2_PR_NUMBER>))

- **Peer review (reviewer: `@Nick-Petersen`):** the data download command in the README's Usage section pulled the dataset from the `main` branch of the Palmer Penguins repository, so future users could get different data if it changed. Replaced `main` in the download URL with commit `8957207` so the same version of the dataset is downloaded every time, in `README.md` and the Makefile`. ([#132](https://github.com/UBC-MDS-2026-27/DSCI-522-Palmer-Penguin-Analysis/pull/132))

- **Peer review (reviewer: `@Nick-Petersen`):** `README.md` and `CONTRIBUTING.md` mentioned `renv.lock` and an R environment, but the analysis uses Python only. These came from the project template before we chose Python and uv. Removed the unused R files (`renv.lock`, `renv/`, `.Rprofile`), their entries in the Docker Hub workflow, and the R instructions in the documentation. ([#133] (https://github.com/UBC-MDS-2026-27/DSCI-522-Palmer-Penguin-Analysis/pull/133))

- **Peer review (reviewer: `@cena06`):** Chinstrap performance is understated. In the confusion matrix, the flipper model identifies only 3 of 17 Chinstraps and the body mass model identifies 0 of 17 (it never predicts Chinstrap). The report says "almost all" were misclassified by body mass. Stating these counts, or adding per-species recall to Table 2, would make this much clearer. ([#136] (https://github.com/UBC-MDS-2026-27/DSCI-522-Palmer-Penguin-Analysis/pull/136))

- **Peer review (reviewer: `@cena06`):** License placeholders and mismatch. The bottom of LICENSE.md still has template text ("LICENSE NAME, e.g. ... CC BY-NC-SA 4.0" and "[MIT]"). Higher up, the same file licenses the report under CC BY-NC-ND 4.0, while README.md says CC BY-NC-SA 4.0. I suggest choosing one, using it in both files, and deleting the template paragraph (keeping the CC0 data set note). ([#135] (https://github.com/UBC-MDS-2026-27/DSCI-522-Palmer-Penguin-Analysis/pull/135))
