
import logging
from datetime import datetime
from time import perf_counter

from flask import Flask, render_template, request, send_file

from config import (
    SECRET_KEY, ORANGEHRM_URL, HEADLESS, CSV_FILE, LOG_FILE
)

from automation.browser import initialize_driver, close_driver
from automation.login import login, verify_login, logout
from automation.employee import (
    validate_employee, navigate_to_pim,
    add_employee, verify_employee
)
from automation.extraction import extract_employees, export_to_csv


app = Flask(__name__)
app.secret_key = SECRET_KEY

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(name)s - %(message)s",
    handlers=[
        logging.StreamHandler(),
        logging.FileHandler(LOG_FILE, encoding="utf-8"),
    ]
)

logger = logging.getLogger(__name__)


@app.route("/")
def dashboard():
    return render_template("dashboard.html", headless=HEADLESS)


@app.route("/run-automation", methods=["POST"])
def run_automation():
    username = request.form.get("username", "").strip()
    password = request.form.get("password", "")
    first_name = request.form.get("first_name", "").strip()
    last_name = request.form.get("last_name", "").strip()
    employee_id = request.form.get("employee_id", "").strip()
    headless = request.form.get("headless") == "true"

    try:
        if not username or not password:
            raise ValueError("Username and password are required.")

        validate_employee(first_name, last_name, employee_id)

    except ValueError as error:
        return render_template(
            "dashboard.html",
            validation_error=str(error),
            headless=headless
        )

    result = {
        "status": "error",
        "message": "Automation failed.",
        "employee": None,
        "employees": [],
        "csv_available": False,
        "duration": 0,
        "record_count": 0,
        "logs": [],
    }

    driver = None
    authenticated = False
    created = False
    start = perf_counter()

    def log_step(message):
        logger.info(message)
        timestamp = datetime.now().strftime("%H:%M:%S")
        result["logs"].append(f"[{timestamp}] {message}")

    def check(success, message):
        if not success:
            raise RuntimeError(message)

    try:
        log_step("Automation started.")

        driver, wait = initialize_driver(headless=headless)
        log_step("Browser initialized.")

        driver.get(ORANGEHRM_URL)

        check(
            login(driver, wait, username, password),
            "Authentication failed. Check credentials or connection."
        )
        authenticated = True

        check(verify_login(driver, wait), "Dashboard verification failed.")
        log_step("Authentication successful.")

        check(navigate_to_pim(driver, wait), "PIM navigation failed.")
        log_step("PIM module loaded.")

        check(
            add_employee(driver, wait, first_name, last_name, employee_id)
        )
        created = True
        log_step("Employee created successfully.")

        employee = verify_employee(driver, wait, employee_id)

        expected = {
            "employee_id": employee_id,
            "first_name": first_name,
            "last_name": last_name,
        }

        check(employee == expected, "Employee verification failed.")

        result["employee"] = employee
        log_step("Employee details verified.")

        employees = extract_employees(driver, wait)

        check(employees is not None, "Employee extraction failed.")

        result["employees"] = employees
        result["record_count"] = len(employees)
        log_step(f"Extracted {len(employees)} employee records.")

        check(
            any(row["Employee ID"] == employee_id for row in employees),
            "Created employee missing from extracted records."
        )

        csv_path = export_to_csv(employees)
        check(csv_path, "CSV export failed.")

        result["csv_available"] = True
        log_step("CSV exported successfully.")

        result["status"] = "success"
        result["message"] = "Employee onboarding completed successfully."

    except RuntimeError as error:
        result["status"] = "partial" if created else "error"
        result["message"] = str(error)
        log_step(f"Failed: {error}")

    except Exception:
        logger.exception("Unexpected automation error.")
        result["status"] = "partial" if created else "error"
        result["message"] = "Unexpected automation error. Review logs."
        log_step(result["message"])

    finally:
        if authenticated:
            try:
                check(logout(driver, wait), "Logout failed.")
                log_step("Logout successful.")

            except Exception:
                logger.exception("Logout unsuccessful.")
                log_step("Warning: Logout unsuccessful.")

                if result["status"] == "success":
                    result["status"] = "partial"
                    result["message"] = "Employee processed, but logout failed."

        if driver is not None:
            if close_driver(driver):
                log_step("Browser closed successfully.")
            else:
                log_step("Warning: Browser cleanup failed.")

                if result["status"] == "success":
                    result["status"] = "partial"
                    result["message"] = "Employee processed, but cleanup failed."

        result["duration"] = round(perf_counter() - start, 2)
        log_step(f"Automation finished in {result['duration']:.2f}s.")

    return render_template(
        "dashboard.html",
        result=result,
        headless=headless
    )


@app.route("/download-csv")
def download_csv():
    if not CSV_FILE.is_file():
        return "CSV file not available.", 404

    return send_file(
        CSV_FILE,
        as_attachment=True,
        download_name="employees.csv"
    )


if __name__ == "__main__":
    app.run(
        host="127.0.0.1",
        port=5000,
        debug=False,
        use_reloader=False
    )
