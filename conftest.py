# conftest.py
import os
import json
import logging
from datetime import datetime
import pytest
import pandas as pd
import allure

# noinspection PyPackageRequirements
try:
    import pytest_html
except ImportError:
    pytest_html = None

from playwright.sync_api import TimeoutError

# ---------------------------------------------------------------------------
# CONSTANTS
# ---------------------------------------------------------------------------

LOG_FILE = "test_execution_log.txt"
REPORT_DIR = "reports"
SCREENSHOT_DIR = os.path.join(REPORT_DIR, "screenshots")

os.makedirs(REPORT_DIR, exist_ok=True)
os.makedirs(SCREENSHOT_DIR, exist_ok=True)

# ---------------------------------------------------------------------------
# LOGGER
# ---------------------------------------------------------------------------

def setup_custom_logger():
    """Initializes a logger that writes to both console and file."""

    if os.path.exists(LOG_FILE):
        os.remove(LOG_FILE)

    logger_obj = logging.getLogger("MyntraTestLogger")
    logger_obj.setLevel(logging.INFO)

    formatter = logging.Formatter(
        "%(asctime)s - %(levelname)s - [%(filename)s:%(funcName)s] - %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S",
    )

    file_handler = logging.FileHandler(LOG_FILE, encoding="utf-8")
    file_handler.setFormatter(formatter)

    console_handler = logging.StreamHandler()
    console_handler.setFormatter(formatter)

    logger_obj.addHandler(file_handler)
    logger_obj.addHandler(console_handler)
    logger_obj.propagate = False

    return logger_obj


# Global logger
logger = setup_custom_logger()


@pytest.fixture(scope="session")
def test_logger():
    return logger


# ---------------------------------------------------------------------------
# PLAYWRIGHT FIXTURES
# ---------------------------------------------------------------------------

@pytest.fixture(scope="session")
def browser_context(playwright, test_logger):
    """Launch Firefox with injected cookies."""

    cookies = []

    # Load cookies safely
    try:
        with open("cookies.json", "r", encoding="utf-8") as f:
            raw_cookies = json.load(f)

        test_logger.info(f"{len(raw_cookies)} cookies loaded from cookies.json")

        for c in raw_cookies:
            c.pop("sameSite", None)
            c.pop("storeId", None)
            cookies.append(c)

    except FileNotFoundError:
        test_logger.warning("cookies.json not found. Starting without session cookies.")
    except Exception as exc:
        test_logger.error(f"Error reading cookies.json: {exc}")

    browser = playwright.chromium.launch(
        headless=False,
        slow_mo=200,
        args=[
            "--disable-http2",
            "--no-sandbox",
            "--start-maximized"  # ⬅ NEW: open in full screen
        ]
    )

    context = browser.new_context(
        ignore_https_errors=True,
        viewport={"width": 1920, "height": 1080},  # ⬅ NEW: fullscreen viewport
        screen={"width": 1920, "height": 1080}  # ⬅ NEW: helps Firefox load UI
    )

    context = browser.new_context(ignore_https_errors=True)

    if cookies:
        try:
            context.add_cookies(cookies)
        except Exception as exc:
            test_logger.error(f"Failed to inject cookies: {exc}")

    yield context

    test_logger.info("Browser context closed.")
    context.close()
    browser.close()


@pytest.fixture(scope="function")
def page(browser_context, test_logger):
    """Create a new page per test."""
    test_logger.info("Opening Playwright page...")
    page_obj = browser_context.new_page()

    try:
        page_obj.goto("https://www.myntra.com", wait_until="domcontentloaded", timeout=60000)
    except Exception as exc:
        test_logger.error(f"Navigation error: {exc}")
        raise

    yield page_obj

    test_logger.info("Closing Playwright page.")
    page_obj.close()


# ---------------------------------------------------------------------------
# DATA FIXTURES
# ---------------------------------------------------------------------------

@pytest.fixture(scope="session")
def ddt_products():
    """Load products list from CSV or fallback."""
    try:
        df = pd.read_csv(os.path.join("data", "product_list.csv"))
        return df["product_name"].tolist()
    except Exception:
        return ["Handkerchief", "Bath Towel"]


@pytest.fixture(scope="session")
def final_product():
    return "Bath Towel"


@pytest.fixture(scope="session")
def address_data():
    return {
        "name": "Surriyaa",
        "mobile": "6374161488",
        "pincode": "603202",
        "house": "155, SRM Nagar",
        "street": "Tech Park, Main Road",
        "locality": "Kanchipuram",
    }


# ---------------------------------------------------------------------------
# PYTEST-HTML REPORT CUSTOMIZATION
# ---------------------------------------------------------------------------

# noinspection PyProtectedMember
def pytest_configure(config):
    if hasattr(config, "_metadata"):
        config._metadata["Project"] = "Myntra E2E Playwright"
        config._metadata["Tester"] = "Surriyaa"
        config._metadata["Browser"] = "Chromium (Playwright)"

    if not config.option.htmlpath:
        config.option.htmlpath = os.path.join(REPORT_DIR, "myntra_report.html")


def pytest_html_report_title(report):
    report.title = "Myntra E2E Automation Report"


def pytest_html_results_summary(prefix, summary, postfix):  # noqa: ARG001
    prefix.extend([
        f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}",
        "<br/>Project: Myntra E2E Playwright",
    ])


def pytest_html_results_table_header(cells):
    cells.insert(1, "Test Name")
    cells.insert(2, "Description")


def pytest_html_results_table_row(report, cells):
    cells.insert(1, report.nodeid)
    cells.insert(2, getattr(report, "description", "") or "")


# ---------------------------------------------------------------------------
# SCREENSHOTS + ALLURE INTEGRATION
# ---------------------------------------------------------------------------

@pytest.hookimpl(hookwrapper=True)
def pytest_runtest_makereport(item, call):  # noqa: ARG001
    outcome = yield
    report = outcome.get_result()

    if report.when != "call":
        return

    extra = getattr(report, "extra", [])

    if report.failed:
        page_obj = item.funcargs.get("page")

        if page_obj:
            safe_name = (
                report.nodeid.replace("::", "_")
                .replace("/", "_")
                .replace("\\", "_")
            )
            screenshot_path = os.path.join(SCREENSHOT_DIR, f"{safe_name}.png")

            try:
                page_obj.screenshot(path=screenshot_path, full_page=True)
            except Exception:
                screenshot_path = None

            if pytest_html and screenshot_path and os.path.exists(screenshot_path):
                # noinspection PyUnresolvedReferences
                extra.append(pytest_html.extras.image(screenshot_path))

            if screenshot_path and os.path.exists(screenshot_path):
                allure.attach.file(
                    screenshot_path,
                    name="Failure Screenshot",
                    attachment_type=allure.attachment_type.PNG,
                )

        if os.path.exists(LOG_FILE):
            allure.attach.file(
                LOG_FILE,
                name="Execution Log",
                attachment_type=allure.attachment_type.TEXT,
            )

    report.extra = extra


# ---------------------------------------------------------------------------
# GUARANTEED REPORT FINALIZATION (EVEN ON CTRL+C)
# ---------------------------------------------------------------------------

def pytest_sessionfinish(session, exitstatus):  # noqa: ARG001
    logger.info("Finalizing reports and flushing logs...")

    for handler in logger.handlers:
        try:
            handler.flush()
        except Exception:
            pass

    try:
        import sys
        sys.stdout.flush()
        sys.stderr.flush()
    except Exception:
        pass

    logger.info("All logs flushed. Reports ready.")
