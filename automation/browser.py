
import logging

from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.support.ui import WebDriverWait

from config import (
    HEADLESS,
    WAIT_TIMEOUT,
    PAGE_LOAD_TIMEOUT
)


logger = logging.getLogger(__name__)


# --------------------------------------------------
# 1. Initialize Chrome Browser
# --------------------------------------------------

def initialize_driver(headless=None):
    """
    Initialize Chrome WebDriver and explicit wait.
    """

    driver = None

    try:

        run_headless = (
            HEADLESS
            if headless is None
            else headless
        )

        logger.info(
            "Initializing Chrome browser. Headless: %s",
            run_headless
        )

        chrome_options = Options()

        # Do not wait for all secondary page resources
        chrome_options.page_load_strategy = "eager"
        # chrome_options.page_load_strategy = "none"

        # Configure browser mode
        if run_headless:

            chrome_options.add_argument(
                "--headless=new"
            )

            chrome_options.add_argument(
                "--window-size=1920,1080"
            )

        else:

            chrome_options.add_argument(
                "--start-maximized"
            )

        chrome_options.add_argument(
            "--disable-notifications"
        )

        # Initialize Chrome
        driver = webdriver.Chrome(
            options=chrome_options
        )

        # Configure page load timeout
        driver.set_page_load_timeout(
            PAGE_LOAD_TIMEOUT
        )

        # Initialize explicit wait
        wait = WebDriverWait(
            driver,
            WAIT_TIMEOUT
        )

        logger.info(
            "Chrome browser initialized successfully."
        )

        logger.info(
            "Page load strategy: %s",
            driver.capabilities.get("pageLoadStrategy")
        )

        return driver, wait

    except Exception:

        logger.exception(
            "Chrome browser initialization failed."
        )

        if driver is not None:
            close_driver(driver)

        raise


# --------------------------------------------------
# 2. Close Chrome Browser
# --------------------------------------------------

def close_driver(driver):
    """
    Close Chrome and release WebDriver resources.
    """

    if driver is None:
        return True

    try:

        driver.quit()

        logger.info(
            "Chrome browser closed successfully."
        )

        return True

    except Exception:

        logger.exception(
            "Failed to close Chrome browser."
        )

        return False
