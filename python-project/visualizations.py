"""
Deadline Detectives - Exploratory Data Analysis and Visualizations
Run after preprocessing:
    python visualizations.py

Creates PNG charts in output/charts and a text summary in output/eda_summary.txt.
Uses Matplotlib only; no seaborn required.
"""
from pathlib import Path
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt

BASE_DIR = Path(__file__).resolve().parent
DATA_FILE = BASE_DIR / "output" / "deadline_detectives_cleaned.csv"
CHART_DIR = BASE_DIR / "output" / "charts"
CHART_DIR.mkdir(parents=True, exist_ok=True)

def save_bar(series, title, xlabel, ylabel, filename, horizontal=False):
    fig, ax = plt.subplots(figsize=(10, 6))
    series = series.sort_values(ascending=horizontal)
    if horizontal:
        bars = ax.barh(series.index.astype(str), series.values)
        ax.set_xlabel(ylabel)
        ax.set_ylabel(xlabel)
    else:
        bars = ax.bar(series.index.astype(str), series.values)
        ax.set_xlabel(xlabel)
        ax.set_ylabel(ylabel)
        plt.xticks(rotation=25, ha="right")
    ax.set_title(title, fontsize=15, weight="bold", pad=16)
    ax.grid(axis="x" if horizontal else "y", alpha=0.25)
    ax.bar_label(bars, padding=3, fmt="%.1f" if any(isinstance(x, (float, np.floating)) for x in series.values) else "%g")
    fig.tight_layout()
    fig.savefig(CHART_DIR / filename, dpi=180, bbox_inches="tight")
    plt.close(fig)

def create_visualizations(df):
    # 1. Main delay reasons
    save_bar(df["Main_Delay_Reason"].value_counts(), "Most Common Assignment Delay Reasons",
             "Delay reason", "Number of records", "01_delay_reasons.png", horizontal=True)

    # 2. Planning habit vs last-minute start: percentage stacked bar
    cross = pd.crosstab(df["Planning_Habit"], df["Last_Minute_Start"], normalize="index") * 100
    ax = cross.plot(kind="bar", stacked=True, figsize=(10, 6), colormap="Blues")
    ax.set_title("Planning Habit vs Last-Minute Starts", fontsize=15, weight="bold", pad=16)
    ax.set_xlabel("Planning habit"); ax.set_ylabel("Percentage of records (%)")
    ax.legend(title="Last-minute start")
    ax.set_ylim(0, 100); ax.grid(axis="y", alpha=0.25)
    plt.xticks(rotation=15, ha="right"); plt.tight_layout()
    plt.savefig(CHART_DIR / "02_planning_vs_last_minute.png", dpi=180, bbox_inches="tight")
    plt.close()

    # 3. Submission status pie
    status = df["Submitted_Late"].value_counts()
    fig, ax = plt.subplots(figsize=(7, 7))
    ax.pie(status.values, labels=status.index, autopct="%1.1f%%", startangle=90,
           wedgeprops={"edgecolor": "white", "linewidth": 2}, textprops={"fontsize": 12})
    ax.set_title("Submission Status: On-Time vs Late", fontsize=15, weight="bold", pad=16)
    fig.tight_layout(); fig.savefig(CHART_DIR / "03_submission_status.png", dpi=180, bbox_inches="tight"); plt.close(fig)

    # 4. Assignment type distribution
    save_bar(df["Assignment_Type"].value_counts(), "Assignment Type Distribution",
             "Assignment type", "Number of records", "04_assignment_type.png", horizontal=True)

    # 5. Workload vs last-minute start
    workload = pd.crosstab(df["Workload"], df["Last_Minute_Start"], normalize="index") * 100
    ax = workload.plot(kind="bar", figsize=(9, 6), colormap="PuBu")
    ax.set_title("Workload vs Last-Minute Starts", fontsize=15, weight="bold", pad=16)
    ax.set_xlabel("Workload"); ax.set_ylabel("Percentage (%)")
    ax.legend(title="Last-minute start"); ax.grid(axis="y", alpha=0.25)
    ax.set_ylim(0, 100); plt.xticks(rotation=0); plt.tight_layout()
    plt.savefig(CHART_DIR / "05_workload_vs_last_minute.png", dpi=180, bbox_inches="tight"); plt.close()

    # 6. Peer group effect vs late submission
    peer = pd.crosstab(df["Peer_Group_Effect"], df["Submitted_Late"], normalize="index") * 100
    ax = peer.plot(kind="bar", figsize=(9, 6), colormap="YlGnBu")
    ax.set_title("Peer-Group Effect vs Late Submission", fontsize=15, weight="bold", pad=16)
    ax.set_xlabel("Peer-group effect"); ax.set_ylabel("Percentage (%)")
    ax.legend(title="Submitted late"); ax.grid(axis="y", alpha=0.25)
    ax.set_ylim(0, 100); plt.xticks(rotation=15, ha="right"); plt.tight_layout()
    plt.savefig(CHART_DIR / "06_peer_effect_vs_late.png", dpi=180, bbox_inches="tight"); plt.close()

    # 7. Preparation hours distribution
    fig, ax = plt.subplots(figsize=(9, 6))
    ax.hist(df["Preparation_Hours"], bins=15, edgecolor="white")
    ax.set_title("Distribution of Assignment Preparation Hours", fontsize=15, weight="bold", pad=16)
    ax.set_xlabel("Preparation hours"); ax.set_ylabel("Number of records")
    ax.grid(axis="y", alpha=0.25)
    fig.tight_layout(); fig.savefig(CHART_DIR / "07_preparation_hours_histogram.png", dpi=180, bbox_inches="tight"); plt.close(fig)

    # 8. Start timing vs preparation hours
    fig, ax = plt.subplots(figsize=(9, 6))
    colors = df["Last_Minute_Start"].map({"Yes": "#e76f51", "No": "#277da1"})
    ax.scatter(df["Started_Days_Before_Deadline"], df["Preparation_Hours"], c=colors, alpha=0.7, edgecolors="white", linewidths=0.4)
    ax.set_title("Start Timing vs Preparation Hours", fontsize=15, weight="bold", pad=16)
    ax.set_xlabel("Days before deadline when work started")
    ax.set_ylabel("Preparation hours")
    ax.grid(alpha=0.25)
    fig.tight_layout(); fig.savefig(CHART_DIR / "08_start_timing_vs_hours.png", dpi=180, bbox_inches="tight"); plt.close(fig)

    # EDA summary for demo
    total = len(df)
    last_pct = (df["Last_Minute_Start"] == "Yes").mean() * 100
    late_pct = (df["Submitted_Late"] == "Yes").mean() * 100
    lines = [
        "DEADLINE DETECTIVES - EDA SUMMARY",
        f"Total cleaned records: {total}",
        f"Last-minute starts (within 2 days): {last_pct:.1f}%",
        f"Late submissions: {late_pct:.1f}%",
        f"Average preparation hours: {df['Preparation_Hours'].mean():.2f}",
        f"Most frequent delay reason: {df['Main_Delay_Reason'].mode().iloc[0]}",
        "",
        "Note: This project dataset is synthetic demonstration data. These results do not represent actual student survey findings."
    ]
    (BASE_DIR / "output" / "eda_summary.txt").write_text("\n".join(lines), encoding="utf-8")
    print("\n".join(lines))
    print(f"\nCharts saved in: {CHART_DIR}")

if __name__ == "__main__":
    if not DATA_FILE.exists():
        raise FileNotFoundError("Cleaned dataset not found. Run: python preprocessing.py")
    data = pd.read_csv(DATA_FILE)
    create_visualizations(data)
