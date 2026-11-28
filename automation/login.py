
import logging

from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import (
    TimeoutException,
    WebDriverException,
    StaleElementReferenceException,
)


logger = logging.getLogger(__name__)


# Authentication locators
USERNAME_FIELD = (By.NAME, "username")
PASSWORD_FIELD = (By.NAME, "password")
LOGIN_BUTTON = (By.CSS_SELECTOR, "button[type='submit']")

LOGIN_ERROR = (
    By.CSS_SELECTOR,
    ".oxd-alert-content-text"
)

DASHBOARD_HEADING = (
    By.XPATH,
    "//h6[normalize-space()='Dashboard']"
)

USER_MENU = (
    By.CSS_SELECTOR,
    ".oxd-userdropdown-tab"
)

LOGOUT_LINK = (
    By.XPATH,
    "//a[normalize-space()='Logout']"
)


def login(driver, wait, username, password):
    """Authenticate using the supplied credentials."""

    logger.info("Starting OrangeHRM authentication.")

    if not username or not password:
        logger.warning("Username or password is missing.")
        return False

    try:
        username_field = wait.until(
            EC.visibility_of_element_located(USERNAME_FIELD)
        )

        password_field = wait.until(
            EC.visibility_of_element_located(PASSWORD_FIELD)
        )

        username_field.clear()
        username_field.send_keys(username)

        password_field.clear()
        password_field.send_keys(password)

        wait.until(
            EC.element_to_be_clickable(LOGIN_BUTTON)
        ).click()

        def authentication_result(browser):
            """Detect successful login or an authentication error."""

            if "/dashboard" in browser.current_url:
                return "success", ""

            for element in browser.find_elements(*LOGIN_ERROR):
                try:
                    if element.is_displayed() and element.text.strip():
                        return "error", element.text.strip()

                except StaleElementReferenceException:
                    continue

            return False

        status, message = wait.until(
            authentication_result,
            message="Authentication response was not received."
        )

        if status == "error":
            logger.warning("Authentication rejected: %s", message)
            return False

        logger.info("Authentication successful.")
        return True

    except TimeoutException:
        logger.error("Authentication timed out.")
        return False

    except WebDriverException:
        logger.exception("Browser error during authentication.")
        return False


def verify_login(driver, wait):
    """Verify that the OrangeHRM dashboard is accessible."""

    try:
        wait.until(
            EC.visibility_of_element_located(DASHBOARD_HEADING),
            message="Dashboard heading was not found."
        )

        logger.info("Dashboard verification successful.")
        return True

    except TimeoutException:
        logger.error("Dashboard verification timed out.")
        return False

    except WebDriverException:
        logger.exception("Dashboard verification failed.")
        return False


def logout(driver, wait):
    """Log out and verify that the login page is displayed."""

    logger.info("Starting OrangeHRM logout.")

    try:
        wait.until(
            EC.element_to_be_clickable(USER_MENU)
        ).click()

        wait.until(
            EC.element_to_be_clickable(LOGOUT_LINK)
        ).click()

        wait.until(
            EC.url_contains("/auth/login")
        )

        wait.until(
            EC.visibility_of_element_located(USERNAME_FIELD),
            message="Login page was not displayed after logout."
        )

        logger.info("Logout completed successfully.")
        return True

    except TimeoutException:
        logger.error("Logout verification timed out.")
        return False

    except WebDriverException:
        logger.exception("Browser error during logout.")
        return False
