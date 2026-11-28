
import logging

from getpass import getpass
from time import perf_counter

from automation.browser import (
    initialize_driver,
    close_driver,
)

from automation.login import (
    login,
    verify_login,
    logout,
)

from automation.employee import (
    validate_employee,
    navigate_to_pim,
    add_employee,
    verify_employee,
)

from config import ORANGEHRM_URL, LOG_FILE


logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(name)s - %(message)s",
    handlers=[
        logging.StreamHandler(),
        logging.FileHandler(LOG_FILE, encoding="utf-8"),
    ]
)

logger = logging.getLogger(__name__)


def main():
    """Run a manual employee operations integration test."""

    driver = None
    wait = None
    authenticated = False
    exit_code = 1

    print("\nOrangeHRM Employee Operations Test")
    print("-" * 45)

    username = input("Username: ").strip()
    password = getpass("Password: ")

    first_name = input("First Name: ").strip()
    last_name = input("Last Name: ").strip()
    employee_id = input("Employee ID: ").strip()

    # Validate all inputs before launching the browser.
    try:
        if not username or not password:
            raise ValueError("Username and password are required.")

        validate_employee(
            first_name,
            last_name,
            employee_id
        )

    except ValueError as error:
        logger.error("Input validation failed: %s", error)
        return 1

    start_time = perf_counter()

    try:
        driver, wait = initialize_driver()

        driver.get(ORANGEHRM_URL)

        if not login(driver, wait, username, password):
            raise RuntimeError("Authentication failed.")

        authenticated = True

        if not verify_login(driver, wait):
            raise RuntimeError("Dashboard verification failed.")

        if not navigate_to_pim(driver, wait):
            raise RuntimeError("PIM navigation failed.")

        creation_start = perf_counter()

        add_employee(
            driver,
            wait,
            first_name,
            last_name,
            employee_id
        )

        creation_duration = perf_counter() - creation_start

        verification_start = perf_counter()

        employee = verify_employee(
            driver,
            wait,
            employee_id
        )

        verification_duration = (
            perf_counter() - verification_start
        )

        if employee is None:
            raise RuntimeError(
                "Employee creation reported success, "
                "but verification failed. "
                "Check OrangeHRM before retrying."
            )

        expected_employee = {
            "employee_id": employee_id,
            "first_name": first_name,
            "last_name": last_name,
        }

        if employee != expected_employee:
            raise RuntimeError(
                "Saved employee details do not match submitted details."
            )

        duration = perf_counter() - start_time

        print("\nEmployee Operations Results")
        print("-" * 45)
        print("Login: PASSED")
        print("Dashboard Verification: PASSED")
        print("PIM Navigation: PASSED")
        print("Employee Creation: PASSED")
        print("Employee Verification: PASSED")

        print("\nVerified Employee Details")
        print("-" * 45)
        print(f"Employee ID: {employee['employee_id']}")
        print(f"First Name: {employee['first_name']}")
        print(f"Last Name: {employee['last_name']}")

        print("\nExecution Performance")
        print("-" * 45)
        print(f"Employee Creation: {creation_duration:.2f}s")
        print(f"Employee Verification: {verification_duration:.2f}s")
        print(f"Time to Verified Employee: {duration:.2f}s")

        input("\nPress Enter to test logout...")

        if not logout(driver, wait):
            raise RuntimeError("Logout failed.")

        authenticated = False

        print("Logout: PASSED")

        exit_code = 0

    except RuntimeError as error:
        logger.error("Employee operations test failed: %s", error)

    except Exception:
        logger.exception("Unexpected employee operations error.")

    finally:
        if driver is not None and authenticated:
            try:
                if not logout(driver, wait):
                    logger.warning("Cleanup logout was unsuccessful.")

            except Exception:
                logger.exception("Cleanup logout failed.")

        if not close_driver(driver):
            exit_code = 1

    if exit_code == 0:
        print("\nEmployee Operations Test: PASSED")
    else:
        print("\nEmployee Operations Test: FAILED")

    return exit_code


if __name__ == "__main__":
    raise SystemExit(main())