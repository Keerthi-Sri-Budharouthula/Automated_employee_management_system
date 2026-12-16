import pandas as pd

from file_handler import( load_employees, save_employees
)

def add_employee():

    df = load_employees()

    employee_id = input("Enter Employee ID: ").strip()

    if not employee_id:
        print("Employee ID cannot be empty.")
        return

    if employee_id in df["employee_id"].values:
        print("Employee ID already exists!")
        return

    name = input("Enter Name: ").strip()
    department = input("Enter Department: ").strip()
    designation = input("Enter Designation: ").strip()

    if not all([name, department,designation]):
        print("All employee details are required.")
        return

    try:
        basic_salary = float(input("Enter Basic Salary: "))
        bonus_rate = float(input("Enter Bonus Percentage: "))
        deduction_rate = float(input("Enter Deduction Percentage: "))

        if basic_salary < 0 or not 0 <= bonus_rate <= 100 or not 0 <= deduction_rate <= 100:
            print("Invalid salary or percentage values.")
            return

    except ValueError:
        print("Please enter valid numeric values.")
        return

    new_employee = {
        "employee_id": employee_id,
        "name": name,
        "department": department,
        "designation": designation,
        "basic_salary": basic_salary,
        "bonus_rate": bonus_rate,
        "deduction_rate": deduction_rate
    }

    df = pd.concat(
        [df, pd.DataFrame([new_employee])],
        ignore_index=True
    )

    save_employees(df)

def view_employees():

    df = load_employees()

    if df.empty:
        print("No employee records found.")
        return

    print("\nEMPLOYEE DETAILS")
    print(df.to_string(index=False))

def search_employee():

    df = load_employees()

    print("\n1. Search by Employee ID")
    print("2. Search by Department")

    choice = input("Enter choice: ")

    if choice == "1":

        emp_id = input("Enter Employee ID: ").strip()

        result = df[df["employee_id"] == emp_id]

    elif choice == "2":

        department = input("Enter Department: ").strip()

        result = df[df["department"].str.lower() == department.lower()]


    else:
        print("Invalid choice!")
        return

    if result.empty:
        print("No matching employee found.")
    else:
        print(result.to_string(index=False))

def update_employee():

    df = load_employees()

    emp_id = input("Enter Employee ID to update: ").strip()

    if emp_id not in df["employee_id"].values:
        print("Employee not found!")
        return

    fields = {
        "1": "name",
        "2": "department",
        "3": "designation",
        "4": "basic_salary",
        "5": "bonus_rate",
        "6": "deduction_rate"

    }

    print("\n1. Name")
    print("\n2. Department")
    print("\n3. Designation")
    print("\n4. Basic Salary")
    print("\n5. Bonus Percentage")
    print("\n6. Deduction Percentage")

    choice = input("Select field to update: ")

    if choice not in fields:
        print("Invalid choice!")
        return

    field = fields[choice]
    new_value = input(f"Enter new {field}: ").strip()

    if not new_value:
        print("Value cannot be empty.")
        return

    if field in ["basic_salary", "bonus_rate", "deduction_rate"]:
        try:
            new_value = float(new_value)

            if field == "basic_salary" and new_value < 0:
                print("Salary cannot be negative.")
                return
            
            if field in ["bonus_rate", "deduction_rate"] and not 0 <= new_value <= 100:
                print("Percentage must be between 0 and 100.")
                return

        except ValueError:
            print("Enter a valid number.")
            return

    df.loc[
        df["employee_id"] == emp_id,
        field
    ] = new_value

    save_employees(df)

def delete_employee():

    df = load_employees()

    emp_id = input("Enter Employee ID to delete: ").strip()

    if emp_id not in df["employee_id"].values:
        print("Employee not found!")
        return

    df = df[df["employee_id"] != emp_id]

    save_employees(df)

    print("employee deleted successfully!")

def sort_employees():

    df = load_employees()

    if df.empty:
        print("No employee records found.")
        return

    df = df.sort_values(
        by="basic_salary",
        ascending=False
    )

    print("\nEmployees sorted by salary:")
    print(df.to_string(index=False))



def generate_employee_id():

    df = load_employees()

    if df.empty:
        return "EMP001"

    numbers = (
        df["employee_id"]
        .str.extract(r"EMP(\d+)", expand=False)
        .dropna()
        .astype(int)
    )

    next_id = numbers.max() + 1 if not numbers.empty else 1

    return f"EMP{next_id:03d}"