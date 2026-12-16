
from file_handler import load_employees
from employee import (
    add_employee,
    view_employees,
    search_employee,
    update_employee,
    delete_employee,
    sort_employees
)

from salary import calculate_salary, export_excel


def salary_report():

    df = load_employees()

    if df.empty:
        print("No employee records available.")
        return

    result = calculate_salary(df)

    print("\nEMPLOYEE SALARY REPORT")

    print(
        result[
            [
                "employee_id",
                "name",
                "basic_salary",
                "bonus",
                "deductions",
                "net_salary"
            ]
        ].to_string(index=False)
    )


def main():

    while True:

        print("\n================================")
        print("   EMPLOYEE MANAGEMENT SYSTEM")
        print("================================")

        print("1. Add Employee")
        print("2. View Employees")
        print("3. Search Employee")
        print("4. Update Employee")
        print("5. Delete Employee")
        print("6. Calculate Salary")
        print("7. Sort Employees by Salary")
        print("8. Export Employee Report to Excel")
        print("9. Exit")

        choice = input("\nEnter your choice: ")

        if choice == "1":
            add_employee()

        elif choice == "2":
            view_employees()

        elif choice == "3":
            search_employee()

        elif choice == "4":
            update_employee()

        elif choice == "5":
            delete_employee()

        elif choice == "6":
            salary_report()

        elif choice == "7":
            sort_employees()

        elif choice == "8":
            df = load_employees()

            if df.empty:
                print("No employees to export.")
            else:
                export_excel(df)

        elif choice == "9":
            print("Thank you for using Employee Management System!")
            break

        else:
            print("Invalid choice! Please try again.")


if __name__ == "__main__":
    main()
