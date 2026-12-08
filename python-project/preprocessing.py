"""
Deadline Detectives - Data Preprocessing
Run from the project folder:
    python preprocessing.py

Input:
    data/deadline_detectives_raw_dirty_dataset.csv

Outputs:
    output/deadline_detectives_cleaned.csv
    output/preprocessing_audit.csv
    output/missing_values_before_after.csv
"""
from pathlib import Path
import pandas as pd
import numpy as np

BASE_DIR = Path(__file__).resolve().parent
RAW_FILE = BASE_DIR / "data" / "deadline_detectives_raw_dirty_dataset.csv"
OUTPUT_DIR = BASE_DIR / "output"
OUTPUT_DIR.mkdir(exist_ok=True)
CLEAN_FILE = OUTPUT_DIR / "deadline_detectives_cleaned.csv"

def preprocess_data(input_file=RAW_FILE):
    df = pd.read_csv(input_file)
    raw_rows, raw_cols = df.shape
    missing_before = int(df.isna().sum().sum())
    audit = []

    # 1. Standardize whitespace and ID formatting.
    for col in df.select_dtypes(include=["object", "string"]).columns:
        df[col] = df[col].astype("string").str.strip()
    if "Respondent_ID" in df.columns:
        df["Respondent_ID"] = df["Respondent_ID"].str.upper()

    # 2. Normalize known variations in categorical labels.
    mappings = {
        "Study_Year": {
            "FIRST YEAR": "1st Year", "1ST YR": "1st Year",
            "2ND YR": "2nd Year", "3RD YEAR": "3rd Year", "4TH YR": "4th Year"
        },
        "Assignment_Type": {
            "PROGRAMMING": "Programming", "THEORY / WRITTEN": "Theory/Written",
            "THEORY WRITTEN": "Theory/Written", "LAB RECORD": "Lab Record",
            "GROUP ASSIGNMENT": "Group Assignment", "GROUP ASSGNMENT": "Group Assignment"
        },
        "Planning_Habit": {
            "USUALLY PLAN": "Usually plan", "SOMETIMES PLAN": "Sometimes plan",
            "RARELY PLAN": "Rarely plan"
        },
        "Workload": {"MODERATE": "Moderate", "HIGH": "High", "LOW": "Low"},
        "Difficulty": {"DIFFICULT": "Difficult", "MODERATE": "Moderate", "EASY": "Easy"},
        "Distraction_Level": {"MEDIUM-ISH": "Moderate"},
        "Peer_Group_Effect": {"GOOD": "Positive", "BAD": "Negative / delays"},
        "Submitted_Late": {"YESS": "Yes", "NOO": "No"}
    }
    for col, mapping in mappings.items():
        if col in df.columns:
            df[col] = df[col].replace(mapping)

    # 3. Convert numerical columns; non-numeric strings become missing.
    numeric_cols = [
        "Time_Given_Days", "Started_Days_Before_Deadline",
        "Preparation_Hours", "Submission_Timing_Days_Relative_to_Deadline"
    ]
    for col in numeric_cols:
        df[col] = pd.to_numeric(df[col], errors="coerce")

    # 4. Range checks: values outside expected ranges are invalid.
    ranges = {
        "Time_Given_Days": (1, 30),
        "Started_Days_Before_Deadline": (0, 30),
        "Preparation_Hours": (0.1, 24),
        "Submission_Timing_Days_Relative_to_Deadline": (-7, 30)
    }
    for col, (low, high) in ranges.items():
        df.loc[~df[col].between(low, high), col] = np.nan

    # 5. Validate categorical columns against permitted labels.
    valid_categories = {
        "Study_Year": ["1st Year", "2nd Year", "3rd Year", "4th Year"],
        "Branch": ["CSE/IT", "ECE/EEE", "Mechanical/Civil", "Other"],
        "Assignment_Type": ["Programming", "Theory/Written", "Lab Record", "Presentation", "Group Assignment"],
        "Difficulty": ["Easy", "Moderate", "Difficult"],
        "Importance": ["Low", "Medium", "High"],
        "Workload": ["Low", "Moderate", "High"],
        "Planning_Habit": ["Usually plan", "Sometimes plan", "Rarely plan"],
        "Distraction_Level": ["Low", "Moderate", "High"],
        "Daily_Screen_Time": ["Below 2 hours", "2–4 hours", "4–6 hours", "Above 6 hours"],
        "Sleep_Duration": ["Below 5 hours", "5–6 hours", "6–8 hours", "Above 8 hours"],
        "Peer_Group_Effect": ["Positive", "Neutral", "Negative / delays"],
        "Main_Delay_Reason": [
            "Poor planning", "Social media / phone", "High workload",
            "Task difficulty", "Low motivation", "Waiting for group members"
        ],
        "Submitted_Late": ["Yes", "No"]
    }
    for col, allowed in valid_categories.items():
        if col in df.columns:
            df.loc[~df[col].isin(allowed), col] = pd.NA

    # 6. Remove exact duplicate rows.
    duplicates_removed = int(df.duplicated().sum())
    df = df.drop_duplicates().copy()

    # 7. Impute missing numeric values with median and categorical with mode.
    imputation_rows = []
    for col in numeric_cols:
        missing = int(df[col].isna().sum())
        if missing:
            median_value = df[col].median()
            df[col] = df[col].fillna(median_value)
            imputation_rows.append({"Column": col, "Method": "Median", "Filled_Count": missing,
                                    "Fill_Value": median_value})
    for col in valid_categories:
        if col in df.columns:
            missing = int(df[col].isna().sum())
            if missing:
                mode_values = df[col].mode(dropna=True)
                fill_value = mode_values.iloc[0] if not mode_values.empty else "Unknown"
                df[col] = df[col].fillna(fill_value)
                imputation_rows.append({"Column": col, "Method": "Mode", "Filled_Count": missing,
                                        "Fill_Value": fill_value})

    # 8. Logical consistency: cannot start before assignment was given.
    df["Started_Days_Before_Deadline"] = np.minimum(
        df["Started_Days_Before_Deadline"], df["Time_Given_Days"]
    )

    # 9. Derive late status from submission timing.
    df.loc[df["Submission_Timing_Days_Relative_to_Deadline"] < 0, "Submitted_Late"] = "Yes"
    df.loc[df["Submission_Timing_Days_Relative_to_Deadline"] >= 0, "Submitted_Late"] = "No"

    # 10. Feature engineering: project-defined two-day threshold.
    df["Last_Minute_Start"] = np.where(
        df["Started_Days_Before_Deadline"] <= 2, "Yes", "No"
    )

    df.to_csv(CLEAN_FILE, index=False)

    # Audit outputs.
    audit_df = pd.DataFrame([
        {"Metric": "Raw rows", "Value": raw_rows},
        {"Metric": "Raw columns", "Value": raw_cols},
        {"Metric": "Exact duplicate rows removed", "Value": duplicates_removed},
        {"Metric": "Cleaned rows", "Value": len(df)},
        {"Metric": "Cleaned columns", "Value": len(df.columns)},
        {"Metric": "Missing cells before cleaning", "Value": missing_before},
        {"Metric": "Missing cells after cleaning", "Value": int(df.isna().sum().sum())}
    ])
    audit_df.to_csv(OUTPUT_DIR / "preprocessing_audit.csv", index=False)
    pd.DataFrame(imputation_rows).to_csv(OUTPUT_DIR / "imputation_details.csv", index=False)

    print("\nPREPROCESSING COMPLETED")
    print(f"Raw dataset: {raw_rows} rows x {raw_cols} columns")
    print(f"Exact duplicate rows removed: {duplicates_removed}")
    print(f"Cleaned dataset: {df.shape[0]} rows x {df.shape[1]} columns")
    print(f"Missing cells before: {missing_before}")
    print(f"Missing cells after: {int(df.isna().sum().sum())}")
    print(f"Saved cleaned data to: {CLEAN_FILE}")
    return df

if __name__ == "__main__":
    preprocess_data()
