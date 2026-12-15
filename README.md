# Are Objectives Worth More Than Their Gold? Early Objectives and Win Probability in Ranked League of Legends

**Author:** Ryan Rajaie
**Date of submission:** December 14, 2026
**Course:** MATH 261A (Regression Theory and Methods), Project 2

This project uses logistic regression to ask whether early objectives in ranked League of Legends (dragons, Voidgrubs and the first tower) are associated with winning beyond the gold lead they come with. The data are 21,026 ranked solo/duo games collected from the Riot Games API. The report source is `analysis/report/objectives_gold.qmd` and the rendered report is `analysis/report/objectives_gold.pdf`.

## Project structure

```
261a-final-proj/
├── README.md
├── 261a-final-proj.Rproj      R project file (open this in RStudio)
├── .gitignore
└── analysis/
    ├── extract_objectives.py     Reads the raw match + timeline JSON and writes one row per game
    ├── output/
    │   └── objectives15.csv      Extracted game-level data used by the report
    └── report/
        ├── objectives_gold.qmd   The project report (Quarto source)
        ├── objectives_gold.pdf   The rendered project report
        └── references.bib        Bibliography (BibTeX)
```

## Reproducing the analysis

The report only needs `analysis/output/objectives15.csv`, which is included. To render it:

1. Install the R packages `tidyverse` and `knitr`, and a TeX distribution for the PDF (for example, run `tinytex::install_tinytex()` in R).
2. Open `261a-final-proj.Rproj` in RStudio, then open `analysis/report/objectives_gold.qmd` and click Render (or run `quarto render analysis/report/objectives_gold.qmd` from the project folder).

To rebuild the dataset from scratch:

1. Download the raw match and timeline files with the collection scripts in my Project 1 repository ([lol-scraper](https://github.com/R-Rajaie/lol-scraper)). They save matches to `data/raw/matches/`, timelines to `data/raw/timelines/` and the sampled players' rank groups to `data/raw/rank_meta/puuid_buckets.json`.
2. Run `python analysis/extract_objectives.py <path to lol-scraper>/data/raw analysis/output/objectives15.csv` (Python 3, standard library only).

Match histories change over time, so a new download will not reproduce the exact same games.

## Data source and license

The data come from the Riot Games API (Match-V5 match and timeline endpoints) and are subject to the [Riot Developer Portal policies](https://developer.riotgames.com/policies/general) and API terms of use. Raw match and timeline files are not redistributed in this repository. The included CSV contains only game-level team differences (gold, objectives, outcome) and match metadata, with no player account identifiers.

This project isn't endorsed by Riot Games and doesn't reflect the views or opinions of Riot Games or anyone officially involved in producing or managing Riot Games properties. Riot Games, and all associated properties are trademarks or registered trademarks of Riot Games, Inc.

## Use of external resources

Anthropic's Claude (Claude Opus 5.5) was used throughout this project. Claude helped narrow the research question and drafted the project proposal, which I edited and submitted. Claude wrote the Python extraction script (`analysis/extract_objectives.py`) and ran it on my laptop, and wrote the R code in the report (models, cross-validation, tables and figures), which I reviewed. Claude also generated a full first draft of the report text, which I then revised. The data collection scripts were written for Project 1.
