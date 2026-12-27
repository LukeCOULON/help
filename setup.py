#!/usr/bin/env python3
# ============================================================
# ARLU INSTALLER
# Automated Installation Engine
# Developed by Luke Coulon
# ============================================================

# ============================================================
# 01. PROJECT CONFIGURATION
# ============================================================

COLORS = {
    "primary": "white",
    "secondary": "bright_white",
    "success": "white",
    "warning": "grey70",
    "error": "bright_white",
    "info": "grey82",
    "muted": "grey50",
    "text": "white",
    "background": "black",
    "border": "grey35",
}

PROJECT_NAME = "ARLU Help"
PROJECT_VERSION = "non versionné"
PROJECT_AUTHOR = "Luke Coulon"
PROJECT_DESCRIPTION = "Sélecteur interactif de dépôts GitHub."

ARLU_NAME = "ARLU INSTALLER"
ARLU_TAGLINE = "AUTOMATED INSTALLATION ENGINE"
ARLU_GITHUB_URL = (
    "https://github.com/LukeCOULON/help"
)

PYTHON_MIN_VERSION = (3, 10)

VENV_NAME = ".venv"
REQUIREMENTS_FILE = "requirements.txt"

# Dependencies required by ARLU itself.
ARLU_DEPENDENCIES = []

# ============================================================
# 02. ENABLED INSTALLATION PAGES
# ============================================================

ENABLED_PAGES = [
    "INITIALIZATION",
    "ENVIRONMENT",
    "DEPENDENCIES",
    "LAUNCH",
    "SUMMARY",
]

# ============================================================
# 03. OPTIONAL PROJECT SETTINGS
# ============================================================

CREATE_DIRECTORIES = False

PROJECT_DIRECTORIES = [
    "data",
    "logs",
    "config",
]

CREATE_CONFIGURATION = False

CONFIGURATION_FILES = [
    # "config.json",
    # ".env",
]

INITIALIZE_DATABASE = False
DOWNLOAD_ASSETS = False
BUILD_PROJECT = False
RUN_TESTS = False
SHOW_LAUNCH_INSTRUCTIONS = False

# ============================================================
# 04. IMPORTS
# ============================================================

import os
import sys
import time
import venv
import platform
import subprocess

from pathlib import Path
from datetime import datetime

# ============================================================
# 05. GLOBAL CONFIGURATION
# ============================================================

ROOT = Path(__file__).resolve().parent
VENV_DIR = ROOT / VENV_NAME
LOG_DIR = ROOT / "logs"

if "--internal" in sys.argv:
    START_TIME = float(
        os.environ.get("ARLU_START_TIME", time.time())
    )

    LOG_FILE = Path(
        os.environ.get(
            "ARLU_LOG_FILE",
            str(
                LOG_DIR /
                f"install_{datetime.now():%Y%m%d_%H%M%S}.log"
            )
        )
    )
else:
    START_TIME = time.time()
    LOG_FILE = LOG_DIR / (
        f"install_{datetime.now():%Y%m%d_%H%M%S}.log"
    )

console = None

# ============================================================
# 06. TERMINAL DISPLAY
# ============================================================

def color_enabled():
    return sys.stdout.isatty() and "NO_COLOR" not in os.environ


COLOR = color_enabled()
GREEN = "\033[38;5;48m" if COLOR else ""
BLUE = "\033[38;5;39m" if COLOR else ""
RED = "\033[31m" if COLOR else ""
DIM = "\033[2m" if COLOR else ""
CYAN = "\033[36m" if COLOR else ""
BOLD = "\033[1m" if COLOR else ""
RESET = "\033[0m" if COLOR else ""
STEP_NUMBER = 0
INSTALL_PLATFORM = "INSTALLATION"


def clear_screen():
    if not sys.stdout.isatty():
        return False
    if os.name == "nt" and not COLOR:
        subprocess.run(["cmd.exe", "/c", "cls"], check=False)
    else:
        sys.stdout.write("\033[2J\033[H")
        sys.stdout.flush()
    return True


def print_banner():
    line = "=" * 58
    print(
        f"\n{CYAN}{BOLD}{line}{RESET}\n"
        f"  {ARLU_NAME}  |  {INSTALL_PLATFORM}\n"
        f"  {ARLU_TAGLINE}\n"
        f"  by {PROJECT_AUTHOR}\n"
        f"{CYAN}{BOLD}{line}{RESET}\n",
        flush=True,
    )


def banner(platform_name):
    global INSTALL_PLATFORM
    INSTALL_PLATFORM = f"INSTALLATION {platform_name.upper()}"
    clear_screen()
    print_banner()


def step(message):
    global STEP_NUMBER
    STEP_NUMBER += 1
    if clear_screen():
        print_banner()
    print(f"\n{BLUE}{BOLD}  {STEP_NUMBER:02d}  >  {message}{RESET}", flush=True)


def done(message):
    print(f"{GREEN}      [OK] {message}{RESET}", flush=True)


def native_separator():
    print("=" * 58)


def native_header():
    global INSTALL_PLATFORM
    INSTALL_PLATFORM = "INSTALLATION"
    clear_screen()
    print_banner()
    print(f"  PROJECT : {PROJECT_NAME}  |  VERSION : {PROJECT_VERSION}")
    print(f"  PYTHON  : {platform.python_version()}  |  PLATFORM : {platform.system()}")
    print(f"  ENV     : {VENV_NAME}\n")


def native_step(message):
    step(message)


def native_info(message):
    print(f"{DIM}      [INFO] {message}{RESET}", flush=True)


def native_success(message):
    done(message)


def native_warning(message):
    print(f"{BLUE}      [WARNING] {message}{RESET}", flush=True)


def native_error(message):
    print(f"{RED}{BOLD}      [ERROR] {message}{RESET}", flush=True)


def native_footer():
    native_separator()
    print(f"{ARLU_NAME} | Developed by {PROJECT_AUTHOR}")
    native_separator()


# ============================================================
# 07. TERMINAL UTILITIES AND LOGGING
# ============================================================

def clear_screen():
    """Clear the terminal only when output is interactive."""
    if not sys.stdout.isatty():
        return False
    if os.name == "nt" and not COLOR:
        subprocess.run(["cmd.exe", "/c", "cls"], check=False)
    else:
        sys.stdout.write("\033[2J\033[H")
        sys.stdout.flush()
    return True


def get_venv_python():
    """Return the Python executable inside the virtual environment."""

    if os.name == "nt":
        return VENV_DIR / "Scripts" / "python.exe"

    return VENV_DIR / "bin" / "python"


def write_log(message):
    """Write persistent installation logs."""

    LOG_DIR.mkdir(parents=True, exist_ok=True)

    with open(LOG_FILE, "a", encoding="utf-8") as file:
        file.write(
            f"[{datetime.now():%Y-%m-%d %H:%M:%S}] "
            f"{message}\n"
        )


def log(message, level="INFO"):
    """Display and persist a concise, consistently styled log entry."""
    timestamp = datetime.now().strftime("%H:%M:%S")
    styles = {
        "INFO": DIM,
        "SUCCESS": GREEN,
        "WARNING": BLUE,
        "ERROR": RED,
        "DEBUG": DIM,
    }
    color = styles.get(level, "")
    print(f"{color}      [{timestamp}] [{level:^7}] {message}{RESET}", flush=True)
    write_log(f"[{level}] {message}")

# ============================================================
# 08. ARLU HEADER AND PAGE SYSTEM
# ============================================================

def page_header(page_name):
    """Display the ARLU banner and the current installation page."""
    global INSTALL_PLATFORM
    INSTALL_PLATFORM = page_name.upper()
    clear_screen()
    print_banner()
    print(f"  PROJECT : {PROJECT_NAME}  |  VERSION : {PROJECT_VERSION}")
    print(f"  PYTHON  : {platform.python_version()}  |  PLATFORM : {platform.system()}")
    print(f"  ENV     : {VENV_NAME}")
    print(f"\n{CYAN}{BOLD}{'=' * 58}{RESET}", flush=True)

def initialize_interface():
    """Initialize the ARLU terminal interface after bootstrap."""
    page_header("INITIALIZATION")
    log("ARLU installation engine initialized.", "SUCCESS")
    log(f"Project: {PROJECT_NAME}")
    log(f"Version: {PROJECT_VERSION}")
    log(f"Developer: {PROJECT_AUTHOR}")
    log(f"GitHub: {ARLU_GITHUB_URL}")

# ============================================================
# 09. COMMAND ENGINE
# ============================================================

def run_silent(command, description):
    """
    Execute a command without displaying raw output.
    All command output is saved to the installation log.
    """

    write_log(f"[INFO] Starting: {description}")

    if not console:
        native_info(f"{description}...")

    with open(LOG_FILE, "a", encoding="utf-8") as output:
        result = subprocess.run(
            command,
            cwd=ROOT,
            stdout=output,
            stderr=subprocess.STDOUT,
            text=True,
            shell=False,
            check=False,
        )

    if result.returncode != 0:
        write_log(
            f"[ERROR] {description} failed "
            f"(exit code {result.returncode})"
        )

        raise RuntimeError(
            f"{description} failed. "
            f"See installation logs: {LOG_FILE}"
        )

    write_log(f"[SUCCESS] {description} completed.")

    if not console:
        native_success(f"{description} completed.")


# ============================================================
# 10. BOOTSTRAP SYSTEM
# ============================================================

def check_python():
    """Check that the current Python version is supported."""

    if sys.version_info[:2] < PYTHON_MIN_VERSION:
        raise RuntimeError(
            f"Python {PYTHON_MIN_VERSION[0]}."
            f"{PYTHON_MIN_VERSION[1]}+ required. "
            f"Found {platform.python_version()}."
        )

    message = (
        f"Python {platform.python_version()} detected."
    )

    write_log(f"[SUCCESS] {message}")

    if not console:
        native_success(message)


def create_environment():
    """Create the virtual environment if it does not exist."""

    python_path = get_venv_python()

    if python_path.exists():
        message = "Existing virtual environment detected."
        write_log(f"[INFO] {message}")

        if not console:
            native_success(message)

        return

    if not console:
        native_step("Creating virtual environment")

    write_log("[INFO] Creating virtual environment...")

    venv.create(
        VENV_DIR,
        with_pip=True,
        clear=False,
    )

    if not python_path.exists():
        raise RuntimeError(
            "Virtual environment creation failed."
        )

    write_log("[SUCCESS] Virtual environment created.")

    if not console:
        native_success("Virtual environment created.")


def install_arlu_dependencies():
    """Install ARLU's internal dependencies inside .venv."""

    if not ARLU_DEPENDENCIES:
        log("No ARLU-specific dependencies are configured.", "INFO")
        return

    python_path = get_venv_python()

    if not console:
        native_step("Installing ARLU dependencies")

    run_silent(
        [
            str(python_path),
            "-m",
            "pip",
            "install",
            "--disable-pip-version-check",
            "--upgrade",
            "pip",
        ],
        "Upgrading pip"
    )

    if ARLU_DEPENDENCIES:
        run_silent(
            [
                str(python_path),
                "-m",
                "pip",
                "install",
                "--disable-pip-version-check",
                *ARLU_DEPENDENCIES,
            ],
            "Installing ARLU internal dependencies"
        )


def restart_inside_environment():
    """Restart this installer using the Python inside .venv."""

    python_path = get_venv_python()

    os.environ["ARLU_START_TIME"] = str(START_TIME)
    os.environ["ARLU_LOG_FILE"] = str(LOG_FILE)

    write_log(
        "[INFO] Restarting installer inside .venv."
    )

    if not console:
        native_step("Starting ARLU installer")
        native_success("Bootstrap completed.")
        native_info("Restarting inside the virtual environment...")
        native_footer()
        time.sleep(1)

    os.execv(
        str(python_path),
        [
            str(python_path),
            str(Path(__file__).resolve()),
            "--internal",
        ]
    )


# ============================================================
# 11. TASK ENGINE
# ============================================================

def execute_task(description, function):
    """Execute a task using the same numbered-step visual language as setup2."""
    step(description)
    log(f"Starting: {description}")
    function()
    done(f"{description} completed.")

def run_page(page_name, tasks):
    """Run all tasks associated with an enabled installation page."""
    if page_name not in ENABLED_PAGES:
        return

    page_header(page_name)
    total = len(tasks)
    if total == 0:
        log("No tasks configured for this page.", "WARNING")
        return

    for description, function in tasks:
        execute_task(description, function)

# ============================================================
# 12. PROJECT TASK FUNCTIONS
# ============================================================

def create_project_directories():
    """Create configured project directories."""

    for directory in PROJECT_DIRECTORIES:
        path = ROOT / directory

        path.mkdir(
            parents=True,
            exist_ok=True
        )

        log(f"Directory ready: {directory}", "SUCCESS")


def create_project_configuration():
    """Create configuration files without overwriting existing ones."""

    for filename in CONFIGURATION_FILES:
        path = ROOT / filename

        if path.exists():
            log(
                f"Existing configuration preserved: {filename}",
                "WARNING"
            )
            continue

        path.parent.mkdir(
            parents=True,
            exist_ok=True
        )

        path.write_text(
            "# Project configuration\n",
            encoding="utf-8"
        )

        log(
            f"Configuration created: {filename}",
            "SUCCESS"
        )


def initialize_project_database():
    """Add the project's database initialization here."""

    log(
        "Database initialization is not configured.",
        "WARNING"
    )


def download_project_assets():
    """Add the project's asset download operations here."""

    log(
        "Asset download is not configured.",
        "WARNING"
    )


def build_project():
    """Add the project's build operations here."""

    log(
        "Build process is not configured.",
        "WARNING"
    )


def run_project_tests():
    """Run tests if a tests directory exists."""

    python_path = get_venv_python()
    test_directory = ROOT / "tests"

    if not test_directory.exists():
        log("No tests directory found.", "WARNING")
        return

    run_silent(
        [
            str(python_path),
            "-m",
            "pytest",
            str(test_directory),
        ],
        "Running project tests"
    )


def show_launch_information():
    """Display project launch information."""
    python_path = get_venv_python()
    log(f"Lancer le sélecteur : {python_path} help.py", "INFO")
    log("Git doit être installé et disponible dans le PATH.", "INFO")


# ============================================================
# 13. PROJECT DEPENDENCIES
# ============================================================

def install_project_dependencies():
    """Install requirements.txt packages inside .venv."""

    python_path = get_venv_python()
    requirements = ROOT / REQUIREMENTS_FILE

    if not requirements.exists():
        log(
            f"{REQUIREMENTS_FILE} not found. Skipping.",
            "WARNING"
        )
        return

    run_silent(
        [
            str(python_path),
            "-m",
            "pip",
            "install",
            "--disable-pip-version-check",
            "-r",
            str(requirements),
        ],
        "Installing project dependencies"
    )


# ============================================================
# 14. VERIFICATION
# ============================================================

def verify_environment():
    """Verify the virtual environment and installed packages."""

    python_path = get_venv_python()

    if not python_path.exists():
        raise RuntimeError(
            "Virtual environment executable not found."
        )

    run_silent(
        [
            str(python_path),
            "-m",
            "pip",
            "check",
        ],
        "Checking installed dependencies"
    )


def verify_venv_exists():
    """Check that the virtual environment exists."""

    if not get_venv_python().exists():
        raise RuntimeError(
            "Virtual environment missing."
        )


# ============================================================
# 15. INSTALLATION PAGES
# ============================================================

PAGES = {
    "ENVIRONMENT": [
        (
            "Checking Python environment",
            check_python
        ),
        (
            "Verifying virtual environment",
            verify_venv_exists
        ),
    ],

    "DEPENDENCIES": [
        (
            "Installing project dependencies",
            install_project_dependencies
        ),
    ],

    "DIRECTORIES": [
        (
            "Creating project directories",
            create_project_directories
        ),
    ],

    "CONFIGURATION": [
        (
            "Creating project configuration",
            create_project_configuration
        ),
    ],

    "DATABASE": [
        (
            "Initializing database",
            initialize_project_database
        ),
    ],

    "ASSETS": [
        (
            "Downloading project assets",
            download_project_assets
        ),
    ],

    "BUILD": [
        (
            "Building project",
            build_project
        ),
    ],

    "TESTS": [
        (
            "Running project tests",
            run_project_tests
        ),
    ],

    "LAUNCH": [
        (
            "Preparing launch instructions",
            show_launch_information
        ),
    ],

    "VERIFICATION": [
        (
            "Verifying environment",
            verify_environment
        ),
    ],
}


# ============================================================
# 16. INSTALLATION SUMMARY
# ============================================================

def show_summary():
    """Display the final installation summary in the setup2 visual style."""
    page_header("INSTALLATION SUMMARY")
    elapsed = time.time() - START_TIME
    line = "-" * 58
    print(f"\n{CYAN}{BOLD}{line}{RESET}")
    print(f"  {BOLD}INSTALLATION COMPLETED SUCCESSFULLY{RESET}")
    print(line)
    rows = [
        ("Installer", ARLU_NAME),
        ("Project", PROJECT_NAME),
        ("Version", PROJECT_VERSION),
        ("Developer", PROJECT_AUTHOR),
        ("Environment", VENV_NAME),
        ("Platform", platform.system()),
        ("Python", platform.python_version()),
        ("Status", "SUCCESS"),
        ("Duration", f"{elapsed:.2f} seconds"),
        ("Log file", str(LOG_FILE)),
        ("GitHub", ARLU_GITHUB_URL),
    ]
    for key, value in rows:
        print(f"  {DIM}{key:<14}{RESET}: {value}")
    print(f"\n{GREEN}{BOLD}      [OK] Your application is ready to use.{RESET}")
    native_footer()

# ============================================================
# 17. ERROR MANAGEMENT
# ============================================================

def handle_error(error):
    """Display and persist fatal installation errors."""
    write_log(f"[FATAL] {repr(error)}")
    page_header("INSTALLATION FAILURE")
    print(f"\n{RED}{BOLD}  INSTALLATION FAILED{RESET}\n")
    print(f"  {error}\n")
    print(f"  {DIM}Detailed logs: {LOG_FILE}{RESET}")
    native_footer()

# ============================================================
# 18. MAIN INSTALLATION ENGINE
# ============================================================

def main():
    """Main ARLU execution flow."""

    internal_mode = "--internal" in sys.argv

    try:
        # ----------------------------------------------------
        # BOOTSTRAP MODE
        # ----------------------------------------------------

        if not internal_mode:
            LOG_DIR.mkdir(
                parents=True,
                exist_ok=True
            )

            native_header()

            native_step("Checking Python")
            check_python()

            native_step("Creating virtual environment")
            create_environment()

            native_step("Installing ARLU dependencies")
            install_arlu_dependencies()

            restart_inside_environment()
            return

        # ----------------------------------------------------
        # ARLU INTERFACE MODE
        # ----------------------------------------------------

        initialize_interface()

        # ----------------------------------------------------
        # ENVIRONMENT
        # ----------------------------------------------------

        if "ENVIRONMENT" in ENABLED_PAGES:
            run_page(
                "ENVIRONMENT",
                PAGES["ENVIRONMENT"]
            )

        # ----------------------------------------------------
        # OPTIONAL PROJECT PAGES
        # ----------------------------------------------------

        optional_pages = [
            "DEPENDENCIES",
            "CONFIGURATION",
            "DIRECTORIES",
            "DATABASE",
            "ASSETS",
            "BUILD",
            "TESTS",
            "LAUNCH",
        ]

        for page in optional_pages:
            if page in ENABLED_PAGES:
                run_page(
                    page,
                    PAGES[page]
                )

        # ----------------------------------------------------
        # FINAL VERIFICATION
        # ----------------------------------------------------

        run_page(
            "VERIFICATION",
            PAGES["VERIFICATION"]
        )

        # ----------------------------------------------------
        # SUMMARY
        # ----------------------------------------------------

        if "SUMMARY" in ENABLED_PAGES:
            show_summary()

    except KeyboardInterrupt:
        handle_error(
            "Installation interrupted by user."
        )
        sys.exit(130)

    except Exception as error:
        handle_error(error)
        sys.exit(1)


# ============================================================
# ENTRY POINT
# ============================================================

if __name__ == "__main__":
    main()
