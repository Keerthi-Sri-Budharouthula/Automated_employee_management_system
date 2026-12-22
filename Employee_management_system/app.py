
import os
from pathlib import Path
from datetime import date

import pandas as pd
from dotenv import load_dotenv

from flask import (
    Flask,
    render_template,
    request,
    redirect,
    url_for,
    flash,
    send_file,
    session
)

from werkzeug.security import check_password_hash

from auth import get_user, login_required, role_required
from payroll import generate_payroll
from employee import generate_employee_id
from file_handler import load_employees, save_employees
from salary import calculate_salary, export_excel


# Load environment variables
load_dotenv()

# Create Flask application
app = Flask(__name__)

app.secret_key = os.getenv("FLASK_SECRET_KEY")

if not app.secret_key:
    raise RuntimeError("FLASK_SECRET_KEY is not configured")

# Session security settings
app.config["SESSION_COOKIE_HTTPONLY"] = True
app.config["SESSION_COOKIE_SAMESITE"] = "Lax"
app.config["SESSION_COOKIE_SECURE"] = False  # True when using HTTPS


# ---------------- LOGIN ----------------

@app.route("/login", methods=["GET", "POST"])
def login():

    if request.method == "POST":

        username = request.form.get("username", "").strip()
        password = request.form.get("password", "")

        user = get_user(username)

        if user and check_password_hash(
            user["password_hash"], password
        ):

            session.clear()

            session["user_id"] = user["user_id"]
            session["username"] = user["username"]
            session["role"] = user["role"]

            flash("Login successful!", "success")

            return redirect(url_for("dashboard"))

        flash("Invalid username or password.", "danger")

    return render_template("login.html")


# ---------------- LOGOUT ----------------

@app.route("/logout", methods=["POST"])
@login_required
def logout():

    session.clear()

    flash("Logged out successfully.", "success")

    return redirect(url_for("login"))


# ---------------- DASHBOARD ----------------

@app.route("/")
@login_required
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

        all_df = load_employees()

        departments = sorted(
            all_df["department"].dropna().unique()
        )

        salary_df = calculate_salary(all_df)

        total_employees = len(all_df)
        total_payroll = salary_df["net_salary"].sum()

        average_salary = salary_df["net_salary"].mean()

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


# ---------------- ADD EMPLOYEE ----------------

@app.route("/add", methods=["GET", "POST"])
@login_required
@role_required("Admin", "HR Manager")
def add_employee():

    if request.method == "POST":

        df = load_employees()

        try:

            emp_id = generate_employee_id()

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

            if (
                salary < 0
                or not 0 <= bonus <= 100
                or not 0 <= deduction <= 100
            ):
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

    return render_template(
        "employee_form.html",
        employee=None
    )


# ---------------- EDIT EMPLOYEE ----------------

@app.route("/edit/<emp_id>", methods=["GET", "POST"])
@login_required
@role_required("Admin", "HR Manager")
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

            if (
                salary < 0
                or not 0 <= bonus <= 100
                or not 0 <= deduction <= 100
            ):
                raise ValueError("Invalid salary or percentage.")

            df.loc[index, [
                "name",
                "department",
                "designation",
                "basic_salary",
                "bonus_rate",
                "deduction_rate"
            ]] = [
                name,
                department,
                designation,
                salary,
                bonus,
                deduction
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


# ---------------- DELETE EMPLOYEE ----------------

@app.route("/delete/<emp_id>", methods=["POST"])
@login_required
@role_required("Admin", "HR Manager")
def delete_employee(emp_id):

    df = load_employees()

    if emp_id not in df["employee_id"].values:

        flash("Employee not found.", "danger")

        return redirect(url_for("dashboard"))

    df = df[df["employee_id"] != emp_id]

    save_employees(df)

    flash("Employee deleted successfully!", "success")

    return redirect(url_for("dashboard"))


# ---------------- EXPORT REPORT ----------------

@app.route("/export")
@login_required
@role_required("Admin", "HR Manager", "Payroll Manager")
def export_report():

    df = load_employees()

    if df.empty:

        flash("No employee data available.", "warning")

        return redirect(url_for("dashboard"))

    export_excel(df)

    return send_file(
        Path("reports/employees_report.xlsx"),
        as_attachment=True
    )


# ---------------- RUN PAYROLL ----------------

@app.route("/payroll/run", methods=["POST"])
@login_required
@role_required("Admin", "Payroll Manager")
def run_payroll():

    month = request.form.get("month", "").strip()

    if not month:
        month = date.today().strftime("%Y-%m")

    try:

        generate_payroll(month)

        flash(
            f"Payroll processing requested for {month}. "
            "Check the payroll report.",
            "success"
        )

    except Exception as e:

        flash(f"Payroll error: {e}", "danger")

    return redirect(url_for("dashboard"))


# ---------------- START APPLICATION ----------------

if __name__ == "__main__":
    app.run(debug=True)
