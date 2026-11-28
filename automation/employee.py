
import logging
import re
from datetime import datetime

from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import (
    TimeoutException,
    WebDriverException,
    StaleElementReferenceException,
)

from config import SCREENSHOT_DIR, ORANGEHRM_URL


logger = logging.getLogger(__name__)


# Employee operation locators
PIM_MENU = (By.XPATH, "//span[normalize-space()='PIM']")
ADD_BUTTON = (By.XPATH, "//*[self::button or self::a][normalize-space()='Add']")

FIRST_NAME = (By.NAME, "firstName")
LAST_NAME = (By.NAME, "lastName")
EMPLOYEE_ID = (
    By.XPATH,
    "//label[normalize-space()='Employee Id']/following::input[1]"
)

SUBMIT_BUTTON = (By.CSS_SELECTOR, "button[type='submit']")
PERSONAL_DETAILS = (By.XPATH, "//h6[normalize-space()='Personal Details']")

VALIDATION_ERRORS = (
    By.CSS_SELECTOR,
    ".oxd-input-field-error-message, .oxd-alert-content-text"
)

TABLE_BODY = (By.CSS_SELECTOR, ".oxd-table-body")
TABLE_ROWS = (By.CSS_SELECTOR, ".oxd-table-body .oxd-table-card")
TABLE_CELLS = (By.CSS_SELECTOR, ".oxd-table-cell")
RECORD_SUMMARY = (By.CSS_SELECTOR, ".orangehrm-horizontal-padding .oxd-text")
LOADING_SPINNER = (By.CSS_SELECTOR, ".oxd-loading-spinner")


class EmployeeCreationError(RuntimeError):
    """Raised when employee creation fails."""


def validate_employee(first_name, last_name, employee_id):
    """Validate employee details before browser operations."""

    if not first_name.strip() or not last_name.strip():
        raise ValueError("First name and last name are required.")

    if len(first_name.strip()) > 30 or len(last_name.strip()) > 30:
        raise ValueError("Employee names must not exceed 30 characters.")

    if not re.fullmatch(r"[A-Za-z0-9]{1,10}", employee_id):
        raise ValueError(
            "Employee ID must contain 1 to 10 alphanumeric characters."
        )


def capture_failure(driver, operation):
    """Capture a screenshot for troubleshooting."""

    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S_%f")
    screenshot_path = SCREENSHOT_DIR / f"{operation}_{timestamp}.png"

    try:
        if driver.save_screenshot(str(screenshot_path)):
            logger.info("Failure screenshot saved: %s", screenshot_path)
        else:
            logger.warning("Browser could not save failure screenshot.")

    except (WebDriverException, OSError):
        logger.warning("Unable to capture failure screenshot.", exc_info=True)


def navigate_to_pim(driver, wait):
    """Navigate to the employee list."""

    logger.info("Navigating to PIM module.")

    try:
        wait.until(EC.element_to_be_clickable(PIM_MENU)).click()
        wait.until(EC.url_contains("/pim/viewEmployeeList"))
        wait.until(EC.element_to_be_clickable(ADD_BUTTON))

        logger.info("PIM module loaded successfully.")
        return True

    except TimeoutException:
        logger.error("PIM navigation timed out.")
        capture_failure(driver, "pim_navigation_failure")
        return False

    except WebDriverException:
        logger.exception("Browser error during PIM navigation.")
        capture_failure(driver, "pim_navigation_failure")
        return False


def add_employee(driver, wait, first_name, last_name, employee_id):
    """Create an employee or raise a meaningful creation error."""

    stage = "Input validation"

    first_name = first_name.strip()
    last_name = last_name.strip()
    employee_id = employee_id.strip()

    try:
        validate_employee(first_name, last_name, employee_id)

        logger.info("Creating employee ID: %s", employee_id)

        stage = "Opening Add Employee form"

        wait.until(EC.element_to_be_clickable(ADD_BUTTON)).click()
        wait.until(EC.url_contains("/pim/addEmployee"))

        stage = "Entering employee details"

        for locator, value in (
            (FIRST_NAME, first_name),
            (LAST_NAME, last_name),
            (EMPLOYEE_ID, employee_id),
        ):
            field = wait.until(EC.visibility_of_element_located(locator))

            if locator == EMPLOYEE_ID:
                field.click()
                field.send_keys(Keys.CONTROL, "a")
                field.send_keys(Keys.BACKSPACE)
            else:
                field.clear()

            field.send_keys(value)

        actual_id = driver.find_element(*EMPLOYEE_ID).get_attribute("value")

        if actual_id != employee_id:
            raise ValueError("Employee ID was not entered correctly.")

        stage = "Submitting employee details"

        wait.until(EC.element_to_be_clickable(SUBMIT_BUTTON)).click()

        stage = "Checking employee creation result"

        def creation_result(browser):
            try:
                if "/pim/viewPersonalDetails/" in browser.current_url:
                    return "success", ""

                for element in browser.find_elements(*VALIDATION_ERRORS):
                    if element.is_displayed() and element.text.strip():
                        return "error", element.text.strip()

            except StaleElementReferenceException:
                return False

            return False

        status, message = wait.until(
            creation_result,
            message="Employee creation response was not received."
        )

        if status == "error":
            logger.warning("Employee creation rejected: %s", message)
            capture_failure(driver, "employee_validation_failure")

            if "already exists" in message.lower() and "employee id" in message.lower():
                message = (
                    "Employee ID already exists. "
                    "Please enter a unique employee ID."
                )

            raise EmployeeCreationError(message)

        stage = "Confirming personal details page"

        wait.until(EC.visibility_of_element_located(PERSONAL_DETAILS))

        logger.info(
            "Employee created successfully. Employee ID: %s",
            employee_id
        )

        return True

    except ValueError as error:
        logger.warning("Employee validation failed: %s", error)
        raise EmployeeCreationError(str(error)) from error

    except TimeoutException as error:
        logger.error("Employee creation timed out at: %s", stage)
        capture_failure(driver, "employee_creation_timeout")

        raise EmployeeCreationError(
            "Employee creation timed out. "
            "Check OrangeHRM before retrying."
        ) from error

    except WebDriverException as error:
        logger.exception("Employee creation failed at: %s", stage)
        capture_failure(driver, "employee_creation_failure")

        raise EmployeeCreationError(
            "Employee creation could not be confirmed. "
            "Check OrangeHRM and logs before retrying."
        ) from error


def verify_employee(driver, wait, employee_id):
    """Search for an employee and return actual saved details."""

    employee_id = employee_id.strip()

    logger.info("Verifying employee ID: %s", employee_id)

    stage = "Opening employee list"

    try:
        employee_list_url = (
            f"{ORANGEHRM_URL}/web/index.php/pim/viewEmployeeList"
        )

        if "/pim/viewEmployeeList" not in driver.current_url:
            driver.get(employee_list_url)

        wait.until(EC.visibility_of_element_located(TABLE_BODY))
        wait.until(EC.invisibility_of_element_located(LOADING_SPINNER))

        stage = "Entering employee search criteria"

        employee_id_field = wait.until(
            EC.visibility_of_element_located(EMPLOYEE_ID)
        )

        employee_id_field.click()
        employee_id_field.send_keys(Keys.CONTROL, "a")
        employee_id_field.send_keys(Keys.BACKSPACE)
        employee_id_field.send_keys(employee_id)

        # Retain table references to detect a search refresh.
        previous_rows = driver.find_elements(*TABLE_ROWS)
        previous_body = driver.find_element(*TABLE_BODY)

        stage = "Searching employee records"

        wait.until(EC.element_to_be_clickable(SUBMIT_BUTTON)).click()

        wait.until(
            EC.any_of(
                EC.visibility_of_element_located(LOADING_SPINNER),
                EC.staleness_of(previous_body),
                *[
                    EC.staleness_of(row)
                    for row in previous_rows[:1]
                ]
            ),
            message="Employee search refresh was not detected."
        )

        wait.until(EC.invisibility_of_element_located(LOADING_SPINNER))

        stage = "Reading employee search results"

        def search_result(browser):
            try:
                for row in browser.find_elements(*TABLE_ROWS):
                    cells = row.find_elements(*TABLE_CELLS)

                    if len(cells) >= 4:
                        values = [cell.text.strip() for cell in cells]

                        if values[1] == employee_id:
                            return {
                                "status": "found",
                                "employee": {
                                    "employee_id": values[1],
                                    "first_name": values[2],
                                    "last_name": values[3],
                                }
                            }

                for element in browser.find_elements(*RECORD_SUMMARY):
                    if (
                        element.is_displayed()
                        and "No Records Found" in element.text
                    ):
                        return {"status": "not_found"}

            except StaleElementReferenceException:
                return False

            return False

        result = wait.until(
            search_result,
            message="Employee search result was not received."
        )

        if result["status"] == "not_found":
            logger.warning("Employee ID %s was not found.", employee_id)
            capture_failure(driver, "employee_not_found")
            return None

        employee = result["employee"]

        logger.info(
            "Employee verified successfully. ID: %s",
            employee["employee_id"]
        )

        return employee

    except TimeoutException:
        logger.error("Employee verification timed out at: %s", stage)
        capture_failure(driver, "employee_verification_timeout")
        return None

    except WebDriverException:
        logger.exception("Employee verification failed at: %s", stage)
        capture_failure(driver, "employee_verification_failure")
        return None
