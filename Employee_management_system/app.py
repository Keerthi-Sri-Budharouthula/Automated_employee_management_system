
from flask import (
    Flask, render_template, request,
    redirect, url_for, flash, send_file
)

import pandas as pd
from pathlib import Path

from payroll import generate_payroll
from datetime import date

from employee import generate_employee_id

from file_handler import load_employees, save_employees
from salary import calculate_salary, export_excel

app = Flask(__name__)
app.secret_key = "change-this-to-a-secret-key"


@app.route("/")
def dashboard():

    df = load_employees()

    search = request.args.get("search", "").strip()
    department = request.args.get("department", "").strip()

    if not df.empty:

        if search:
            df = df[
                df["employee_id"].str.contains(
                    search, case=False, na=False
                ) |
                df["name"].str.contains(
                    search, case=False, na=False
                )
            ]

        if department:
            df = df[
                df["department"].str.lower() ==
                department.lower()
            ]

        departments = sorted(
            load_employees()["department"].dropna().unique()
        )

        all_df = load_employees()
        salary_df = calculate_salary(all_df)

        total_employees = len(all_df)
        total_payroll = salary_df["net_salary"].sum()
        average_salary = (
            salary_df["net_salary"].mean()
        ) 

        department_count = len(departments)

        df = calculate_salary(df)

    else:
        departments = []
        total_employees = 0
        total_payroll = 0
        average_salary = 0
        department_count = 0

    return render_template(
        "index.html",
        employees=df.to_dict("records"),
        departments=departments,
        total_employees=total_employees,
        total_payroll=round(total_payroll, 2),
        average_salary=round(average_salary, 2),
        department_count=department_count,
        search=search,
        selected_department=department
    )


@app.route("/add", methods=["GET", "POST"])
def add_employee():

    if request.method == "POST":

        df = load_employees()

        try:
            emp_id =  generate_employee_id()
            name = request.form["name"].strip()
            department = request.form["department"].strip()
            designation = request.form["designation"].strip()

            salary = float(request.form["basic_salary"])
            bonus = float(request.form["bonus_rate"])
            deduction = float(request.form["deduction_rate"])

            if not all([emp_id, name, department, designation]):
                raise ValueError("All fields are required.")

            if emp_id in df["employee_id"].values:
                raise ValueError("Employee ID already exists.")

            if salary < 0 or not 0 <= bonus <= 100 or not 0 <= deduction <= 100:
                raise ValueError("Invalid salary or percentage.")

            new_employee = {
                "employee_id": emp_id,
                "name": name,
                "department": department,
                "designation": designation,
                "basic_salary": salary,
                "bonus_rate": bonus,
                "deduction_rate": deduction
            }

            df = pd.concat(
                [df, pd.DataFrame([new_employee])],
                ignore_index=True
            )

            save_employees(df)

            flash("Employee added successfully!", "success")
            return redirect(url_for("dashboard"))

        except (ValueError, KeyError) as e:
            flash(str(e), "danger")

    return render_template("employee_form.html", employee=None)


@app.route("/edit/<emp_id>", methods=["GET", "POST"])
def edit_employee(emp_id):

    df = load_employees()

    matches = df.index[df["employee_id"] == emp_id]

    if len(matches) == 0:
        flash("Employee not found.", "danger")
        return redirect(url_for("dashboard"))

    index = matches[0]

    if request.method == "POST":

        try:
            name = request.form["name"].strip()
            department = request.form["department"].strip()
            designation = request.form["designation"].strip()

            salary = float(request.form["basic_salary"])
            bonus = float(request.form["bonus_rate"])
            deduction = float(request.form["deduction_rate"])

            if not all([name, department, designation]):
                raise ValueError("All fields are required.")

            if salary < 0 or not 0 <= bonus <= 100 or not 0 <= deduction <= 100:
                raise ValueError("Invalid salary or percentage.")

            df.loc[index, [
                "name", "department", "designation",
                "basic_salary", "bonus_rate", "deduction_rate"
            ]] = [
                name, department, designation,
                salary, bonus, deduction
            ]

            save_employees(df)

            flash("Employee updated successfully!", "success")
            return redirect(url_for("dashboard"))

        except (ValueError, KeyError) as e:
            flash(str(e), "danger")

    employee = df.loc[index].to_dict()

    return render_template(
        "employee_form.html",
        employee=employee
    )


@app.route("/delete/<emp_id>", methods=["POST"])
def delete_employee(emp_id):

    df = load_employees()

    if emp_id not in df["employee_id"].values:
        flash("Employee not found.", "danger")
        return redirect(url_for("dashboard"))

    df = df[df["employee_id"] != emp_id]

    save_employees(df)

    flash("Employee deleted successfully!", "success")

    return redirect(url_for("dashboard"))


@app.route("/export")
def export_report():

    df = load_employees()

    if df.empty:
        flash("No employee data available.", "warning")
        return redirect(url_for("dashboard"))

    export_excel(df)

    return send_file(
        Path("reports/employee_report.xlsx"),
        as_attachment=True
    )


@app.route("/payroll/run", methods=["POST"])
def run_payroll():

    month = request.form.get("month", "").strip()

    if not month:
        month = date.today().strftime("%Y-%m")

    try:
        generate_payroll(month)

        flash(
            f"Payroll processing requested for {month}. Check the payroll report.",
            "success"
        )

    except Exception as e:
        flash(f"Payroll error: {e}", "danger")

    return redirect(url_for("dashboard"))





if __name__ == "__main__":
    app.run(debug=True)
