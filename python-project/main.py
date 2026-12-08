"""
Run the complete Deadline Detectives pipeline:
    python main.py
"""
from preprocessing import preprocess_data
from visualizations import create_visualizations

def main():
    cleaned = preprocess_data()
    create_visualizations(cleaned)
    print("\nALL TASKS COMPLETED.")
    print("1. Cleaned dataset: output/deadline_detectives_cleaned.csv")
    print("2. Audit files: output/")
    print("3. Graphs: output/charts/")

if __name__ == "__main__":
    main()
