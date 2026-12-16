
import schedule
import time
from datetime import date

from automation import backup_data
from payroll import generate_payroll


def monthly_payroll():

    today = date.today()

    if today.day == 1:

        month = today.strftime("%Y-%m")

        generate_payroll(month)


# Automatic backup every day at 9 PM
schedule.every().day.at("21:00").do(backup_data)

# Check and generate payroll every month at 9 AM on day 1
schedule.every().day.at("09:00").do(monthly_payroll)


print("Employee Management Automation Started")
print("Daily backup: 9:00 PM")
print("Monthly payroll: 1st day at 9:00 AM")


while True:

    schedule.run_pending()

    time.sleep(30)
