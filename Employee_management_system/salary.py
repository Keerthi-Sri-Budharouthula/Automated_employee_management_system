import pandas as pd 
import numpy as np
from pathlib import Path

#This function takes employee salary data from a Pandas DataFrame and calculates employee bonuses and deductions.
def calculate_salary(df):

    df = df.copy()

    basic = df["basic_salary"].to_numpy(dtype=float)

    bonus_rate = df["bonus_rate"].to_numpy(dtype=float)

    deduction_rate = df["deduction_rate"].to_numpy(dtype=float)

    #Calculate bonus

    df["bonus"] = np.round(basic*bonus_rate/100, 2)

    #calculate deduction
    df["deductions"] = np.round(basic*deduction_rate/100, 2)

    #calculate net_salary
    df["net_salary"] = np.round(basic+ df["bonus"]- df["deductions"], 2)

    return df

#This function takes employee data, calculates salaries, creates an Excel report, and generates a department-wise salary summary.
def export_excel(df):

    Path("reports").mkdir(exist_ok=True)

    file_path = "reports/employees_report.xlsx"

    df = calculate_salary(df)

    with pd.ExcelWriter( file_path, engine = "openpyxl") as writer:

        df.to_excel( writer, sheet_name = "Employee Details", index=False)

        summary = df.groupby("department").agg(
            employee_count=("employee_id", "count"),
            total_salary=("net_salary","sum"),
            average_salary=("net_salary", "mean")
        ).round(2)


        summary.to_excel(
            writer,
            sheet_name="Department Summary"
        )

    print(f"Excel report exported: {file_path}")











