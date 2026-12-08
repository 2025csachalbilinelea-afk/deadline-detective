# Deadline Detectives - VS Code Project

## Project contents
- `data/deadline_detectives_raw_dirty_dataset.csv` : raw synthetic dataset containing data-quality issues.
- `preprocessing.py` : cleaning, validation, duplicate removal, imputation and feature engineering.
- `visualizations.py` : creates 8 charts using Matplotlib.
- `main.py` : runs the complete pipeline.
- `output/` : generated cleaned data, audit files, EDA summary and charts.

## Run in VS Code
1. Extract this folder.
2. Open the folder in VS Code.
3. Install Python 3.10+ and the Python extension.
4. Open Terminal > New Terminal.
5. Create a virtual environment (optional but recommended):
   - Windows: `py -m venv .venv`
   - Activate: `.venv\Scripts\activate`
6. Install libraries:
   `python -m pip install -r requirements.txt`
7. Run the complete project:
   `python main.py`

If `python` is not recognized on Windows, try `py main.py`.

## Run one part at a time
- `python preprocessing.py` : creates cleaned dataset and audit CSVs.
- `python visualizations.py` : creates graphs from the cleaned dataset.

## Generated graph files
1. `01_delay_reasons.png`
2. `02_planning_vs_last_minute.png`
3. `03_submission_status.png`
4. `04_assignment_type.png`
5. `05_workload_vs_last_minute.png`
6. `06_peer_effect_vs_late.png`
7. `07_preparation_hours_histogram.png`
8. `08_start_timing_vs_hours.png`

## Important note
The supplied data are synthetic demonstration data, not genuine survey responses. The `Last_Minute_Start` variable is defined in this project as starting within two days of the deadline. Report findings as patterns in the synthetic dataset only, not as facts about all students. Descriptive charts do not establish causation.
