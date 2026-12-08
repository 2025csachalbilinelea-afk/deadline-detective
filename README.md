# Deadline Detectives

A student assignment-behaviour analytics mini project demonstrating data preprocessing, exploratory data analysis, and interactive visualization.

## Live dashboard
This repository is configured for GitHub Pages. The entry page is `index.html` in the repository root.

## Python project
The `python-project/` folder contains the reproducible Python workflow.

### Run locally
```bash
cd python-project
python -m pip install -r requirements.txt
python main.py
```

Generated cleaned data, audit summaries, and charts are saved in `python-project/output/`.

## Data note
The included records are synthetic demonstration data, not genuine student survey responses. Reported percentages and patterns describe only this synthetic dataset and should not be generalized to actual students.

## Project-defined indicator
`Last_Minute_Start` is marked Yes when the recorded assignment start is within two days of the deadline. This is an operational definition selected for this prototype, not a validated psychological measure.
