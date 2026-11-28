
import logging
from getpass import getpass
from time import perf_counter

import pandas as pd

from automation.browser import initialize_driver, close_driver
from automation.login import login, verify_login, logout
from automation.extraction import extract_employees, export_to_csv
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
    driver = None
    authenticated = False
    exit_code = 1

    print("\nOrangeHRM Data Extraction Test")
    print("-" * 40)

    username = input("Username: ").strip()
    password = getpass("Password: ")

    if not username or not password:
        logger.error("Username and password are required.")
        return 1

    start = perf_counter()

    try:
        driver, wait = initialize_driver()
        driver.get(ORANGEHRM_URL)

        if not login(driver, wait, username, password):
            raise RuntimeError("Authentication failed.")

        authenticated = True

        if not verify_login(driver, wait):
            raise RuntimeError("Dashboard verification failed.")

        extraction_start = perf_counter()
        employees = extract_employees(driver, wait)
        extraction_time = perf_counter() - extraction_start

        if employees is None:
            raise RuntimeError("Employee extraction failed.")

        csv_path = export_to_csv(employees)

        if not csv_path:
            raise RuntimeError("CSV export failed.")

        dataframe = pd.read_csv(
            csv_path, dtype=str, keep_default_na=False
        )

        if dataframe.to_dict("records") != employees:
            raise RuntimeError("CSV content verification failed.")

        print("\nData Extraction Results")
        print("-" * 40)
        print("Employee Extraction: PASSED")
        print("CSV Export: PASSED")
        print("CSV Verification: PASSED")
        print(f"Total Records: {len(employees)}")
        print(f"Extraction Time: {extraction_time:.2f}s")
        print(f"CSV File: {csv_path}")

        print("\nEmployee Preview")
        print(dataframe.head().to_string(index=False))

        exit_code = 0

    except RuntimeError as error:
        logger.error("Extraction test failed: %s", error)

    except Exception:
        logger.exception("Unexpected extraction error.")

    finally:
        if authenticated:
            try:
                if not logout(driver, wait):
                    exit_code = 1
            except Exception:
                logger.exception("Logout failed.")
                exit_code = 1

        if not close_driver(driver):
            exit_code = 1

    print(f"\nTotal Execution Time: {perf_counter() - start:.2f}s")
    print("Data Extraction Test:", "PASSED" if exit_code == 0 else "FAILED")

    return exit_code


if __name__ == "__main__":
    raise SystemExit(main())
