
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
    """Run a manual authentication integration test."""

    driver = None
    wait = None
    authenticated = False
    exit_code = 1

    print("\nOrangeHRM Authentication Test")
    print("-" * 40)

    username = input("Username: ").strip()
    password = getpass("Password: ")

    if not username or not password:
        logger.error("Username and password are required.")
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

        duration = perf_counter() - start_time

        print("\nAuthentication Results")
        print("-" * 40)
        print("Login: PASSED")
        print("Dashboard Verification: PASSED")
        print(f"Time to Dashboard: {duration:.2f} seconds")

        input("\nPress Enter to test logout...")

        if not logout(driver, wait):
            raise RuntimeError("Logout failed.")

        authenticated = False

        print("Logout: PASSED")

        exit_code = 0

    except Exception:
        logger.exception("Authentication test failed.")

    finally:
        if driver is not None and authenticated:
            if not logout(driver, wait):
                logger.warning("Cleanup logout was unsuccessful.")

        if not close_driver(driver):
            exit_code = 1

    if exit_code == 0:
        print("\nAuthentication Test: PASSED")
    else:
        print("\nAuthentication Test: FAILED")

    return exit_code


if __name__ == "__main__":
    raise SystemExit(main())
