
import logging

from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC

from automation.browser import (
    initialize_driver,
    close_driver
)

from config import ORANGEHRM_URL, LOG_FILE


# --------------------------------------------------
# Logging Configuration
# --------------------------------------------------

logging.basicConfig(
    level=logging.INFO,
    format=(
        "%(asctime)s - %(levelname)s - "
        "%(name)s - %(message)s"
    ),
    handlers=[
        logging.StreamHandler(),
        logging.FileHandler(
            LOG_FILE,
            encoding="utf-8"
        )
    ]
)

logger = logging.getLogger(__name__)


# --------------------------------------------------
# Browser Integration Test
# --------------------------------------------------

def main():

    driver = None
    exit_code = 0

    try:

        # Initialize browser
        driver, wait = initialize_driver()

        # Open OrangeHRM
        driver.get(ORANGEHRM_URL)

        # Verify login page is accessible
        wait.until(
            EC.visibility_of_element_located(
                (By.NAME, "username")
            )
        )

        logger.info(
            "OrangeHRM login page loaded successfully."
        )

        print("\nBrowser Test Results")
        print("-" * 40)
        print("Page Title:", driver.title)
        print("Current URL:", driver.current_url)
        print("Browser Test: PASSED")

        input(
            "\nPress Enter to close the browser..."
        )

    except Exception:

        logger.exception("Browser test failed.")

        print("\nBrowser Test: FAILED")

        exit_code = 1

    finally:

        if not close_driver(driver):
            exit_code = 1

    return exit_code


if __name__ == "__main__":
    raise SystemExit(main())
