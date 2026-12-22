
import schedule
import time

from datetime import date

from automation import backup_data
from payroll import generate_payroll


# Daily backup function
def daily_backup():

    print("Starting daily backup...")

    backup_data()


# Monthly payroll function
def monthly_payroll():

    today = date.today()

    if today.day == 1:

        month = today.strftime("%Y-%m")

        print(f"Generating payroll for {month}")

        generate_payroll(month)


# Schedule backup every day at 11 PM
schedule.every().day.at("23:00").do(daily_backup)


# Check daily whether it is the first day of the month
schedule.every().day.at("09:00").do(monthly_payroll)


print("Background scheduler started...")


# Keep scheduler running
while True:

    schedule.run_pending()

    time.sleep(30)
