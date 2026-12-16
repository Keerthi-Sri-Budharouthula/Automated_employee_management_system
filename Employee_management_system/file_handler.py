import pandas as pd
from pathlib import Path

#This code is used to create an employee CSV file if it doesn't exist and read employee details from that CSV file using Pandas.

DATA_DIR =Path("data")
CSV_FILE = DATA_DIR/ "employees.csv"

COLUMNS = [
    "employee_id",
    "name",
    "department",
    "designation",
    "basic_salary",
    "bonus_rate",
    "deduction_rate"
]

def initialize_file():
    DATA_DIR.mkdir(exist_ok=True)

    if not CSV_FILE.exists():
        df = pd.DataFrame(columns=COLUMNS)
        df.to_csv(CSV_FILE, index=False)

def load_employees():
    initialize_file()

    return pd.read_csv(CSV_FILE, dtype={"employee_id": str})

def save_employees(df):
    df.to_csv(CSV_FILE, index=False)
    print("Employee records saved successfully!")