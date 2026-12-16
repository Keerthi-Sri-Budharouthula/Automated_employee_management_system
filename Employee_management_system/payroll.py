
import pandas as pd
import numpy as np

from pathlib import Path
from datetime import date

from file_handler import load_employees


DATA_DIR = Path("data")
REPORT_DIR = Path("reports")

DATA_DIR.mkdir(exist_ok=True)
REPORT_DIR.mkdir(exist_ok=True)

PAYROLL_FILE = DATA_DIR / "payroll.csv"


def generate_payroll(month=None):

    if month is None:
        month = date.today().strftime("%Y-%m")

    employees = load_employees()

    if employees.empty:
        print("No employees available.")
        return

    # Check if payroll already exists
    if PAYROLL_FILE.exists():

        old_payroll = pd.read_csv(
            PAYROLL_FILE,
            dtype={"employee_id": str}
        )

        if not old_payroll.empty:
            if (
                old_payroll["month"] == month
            ).any():
                print(f"Payroll already generated for {month}")
                return

    payroll = employees.copy()

    basic = payroll["basic_salary"].to_numpy(dtype=float)

    bonus_rate = payroll["bonus_rate"].to_numpy(dtype=float)

    deduction_rate = payroll["deduction_rate"].to_numpy(dtype=float)

    payroll["bonus"] = np.round(
        basic * bonus_rate / 100, 2
    )

    payroll["deductions"] = np.round(
        basic * deduction_rate / 100, 2
    )

    payroll["net_salary"] = np.round(
        basic + payroll["bonus"] - payroll["deductions"], 2
    )

    payroll["month"] = month

    columns = [
        "month",
        "employee_id",
        "name",
        "department",
        "basic_salary",
        "bonus",
        "deductions",
        "net_salary"
    ]

    payroll = payroll[columns]

    if PAYROLL_FILE.exists():
        old_payroll = pd.read_csv(
            PAYROLL_FILE,
            dtype={"employee_id": str}
        )

        payroll = pd.concat(
            [old_payroll, payroll],
            ignore_index=True
        )

    payroll.to_csv(PAYROLL_FILE, index=False)

    # Export monthly Excel report
    excel_file = REPORT_DIR / f"payroll_{month}.xlsx"

    with pd.ExcelWriter(excel_file, engine="openpyxl") as writer:

        payroll[payroll["month"] == month].to_excel(
            writer,
            sheet_name="Monthly Payroll",
            index=False
        )

        summary = payroll[
            payroll["month"] == month
        ].groupby("department").agg(
            employees=("employee_id", "count"),
            total_payroll=("net_salary", "sum"),
            average_salary=("net_salary", "mean")
        ).round(2)

        summary.to_excel(
            writer,
            sheet_name="Department Summary"
        )

    print(f"Payroll generated for {month}")
    print(f"Report saved: {excel_file}")
