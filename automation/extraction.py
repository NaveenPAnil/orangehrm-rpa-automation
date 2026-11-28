
import logging

import pandas as pd

from selenium.webdriver.common.by import By
from selenium.common.exceptions import (
    TimeoutException,
    WebDriverException,
    StaleElementReferenceException,
)

from automation.employee import capture_failure
from config import ORANGEHRM_URL, CSV_FILE


logger = logging.getLogger(__name__)

TABLE_ROWS = (By.CSS_SELECTOR, ".oxd-table-body .oxd-table-card")
TABLE_CELLS = (By.CSS_SELECTOR, ".oxd-table-cell")
RECORD_SUMMARY = (By.CSS_SELECTOR, ".orangehrm-horizontal-padding .oxd-text")
SPINNER = (By.CSS_SELECTOR, ".oxd-loading-spinner")

NEXT_PAGE = (
    By.XPATH,
    "//button[.//i[contains(@class, 'bi-chevron-right')]]"
)

CSV_COLUMNS = [
    "Employee ID",
    "First Name",
    "Last Name",
    "Job Title",
    "Employment Status",
    "Sub Unit",
    "Supervisor",
]



def read_table(driver):
    """Return loaded employee records or False while loading."""

    try:
        if any(e.is_displayed() for e in driver.find_elements(*SPINNER)):
            return False

        records = []

        for row in driver.find_elements(*TABLE_ROWS):
            cells = row.find_elements(*TABLE_CELLS)

            if len(cells) < 8:
                raise ValueError("Unexpected employee table structure.")

            values = [cell.text.strip() for cell in cells[1:8]]
            records.append(dict(zip(CSV_COLUMNS, values)))

        if records:
            return {"records": records}

        if any(
            "No Records Found" in e.text
            for e in driver.find_elements(*RECORD_SUMMARY)
        ):
            return {"records": []}

    except StaleElementReferenceException:
        return False

    return False



def extract_employees(driver, wait):
    """Extract employee records from all available pages."""

    employees = []
    seen_pages = set()

    try:
        logger.info("Starting employee extraction.")

        driver.get(
            f"{ORANGEHRM_URL}/web/index.php/pim/viewEmployeeList"
        )

        result = wait.until(read_table)

        while True:
            records = result["records"]
            signature = tuple(tuple(row.values()) for row in records)

            if signature in seen_pages:
                raise ValueError("Repeated employee page detected.")

            seen_pages.add(signature)
            employees.extend(records)

            logger.info(
                "Page %s extracted: %s records.",
                len(seen_pages), len(records)
            )

            next_button = next(
                (
                    button for button in driver.find_elements(*NEXT_PAGE)
                    if button.is_displayed() and button.is_enabled()
                ),
                None
            )

            if next_button is None:
                break

            next_button.click()

            def page_changed(browser):
                data = read_table(browser)

                if data and data["records"]:
                    current_signature = tuple(
                        tuple(row.values()) for row in data["records"]
                    )

                    if current_signature != signature:
                        return data

                return False

            result = wait.until(page_changed,message="Employee pagination did not advance.")

        logger.info("Extraction completed: %s records.", len(employees))
        return employees

    except (TimeoutException, WebDriverException, ValueError) as error:
        logger.error("Employee extraction failed: %s", error)
        capture_failure(driver, "extraction_failure")
        return None


def export_to_csv(employees):
    """Export extracted employee records to CSV."""

    if employees is None:
        logger.error("CSV export skipped: extraction failed.")
        return None

    try:
        pd.DataFrame(employees, columns=CSV_COLUMNS).to_csv(
            CSV_FILE,
            index=False,
            encoding="utf-8-sig"
        )

        logger.info("CSV exported successfully: %s", CSV_FILE)
        return str(CSV_FILE)

    except (OSError, ValueError, TypeError):
        logger.exception("CSV export failed.")
        return None
