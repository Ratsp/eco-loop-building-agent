"""
Eco-Loop Building Agents - Configuration Module

Centralizes all configuration, environment variables, and path resolution
for the entire application.
"""

import os
import sys
import glob
import logging
from pathlib import Path
from typing import Optional
from dotenv import load_dotenv

# ─── Load environment ────────────────────────────────────────────────────────
load_dotenv()

# ─── Project Paths ───────────────────────────────────────────────────────────
PROJECT_ROOT = Path(__file__).parent.resolve()
SRC_DIR = PROJECT_ROOT / "src"
DATA_DIR = PROJECT_ROOT / "data"
LOGS_DIR = PROJECT_ROOT / "logs"
REPORTS_DIR = PROJECT_ROOT / "reports"
DOCS_DIR = PROJECT_ROOT / "docs"

# Ensure directories exist
for d in [DATA_DIR, LOGS_DIR, REPORTS_DIR, DATA_DIR / "idf", DATA_DIR / "epw", DATA_DIR / "output"]:
    d.mkdir(parents=True, exist_ok=True)


def find_energyplus_installation() -> Optional[str]:
    """
    Auto-detect EnergyPlus installation directory.
    
    Searches common installation paths on Windows, Linux, and macOS.
    Returns the path to the EnergyPlus directory if found, else None.
    """
    env_path = os.getenv("ENERGYPLUS_DIR")
    if env_path and os.path.isdir(env_path):
        return env_path

    search_paths = []
    if sys.platform == "win32":
        # Windows: check C:/ and Program Files
        for drive in ["C:", "D:", "E:"]:
            search_paths.extend(glob.glob(f"{drive}/EnergyPlusV*"))
            search_paths.extend(glob.glob(f"{drive}/Program Files/EnergyPlusV*"))
            search_paths.extend(glob.glob(f"{drive}/Program Files (x86)/EnergyPlusV*"))
    elif sys.platform == "darwin":
        search_paths.extend(glob.glob("/Applications/EnergyPlus-*"))
        search_paths.extend(glob.glob("/usr/local/EnergyPlus-*"))
    else:
        search_paths.extend(glob.glob("/usr/local/EnergyPlus-*"))
        search_paths.extend(glob.glob("/opt/EnergyPlus-*"))

    if search_paths:
        # Sort descending to get latest version
        search_paths.sort(reverse=True)
        return search_paths[0]
    
    return None


# ─── EnergyPlus Configuration ───────────────────────────────────────────────
ENERGYPLUS_DIR = find_energyplus_installation()
ENERGYPLUS_EXE = None
if ENERGYPLUS_DIR:
    exe_name = "energyplus.exe" if sys.platform == "win32" else "energyplus"
    candidate = os.path.join(ENERGYPLUS_DIR, exe_name)
    if os.path.isfile(candidate):
        ENERGYPLUS_EXE = candidate

# ─── Groq Configuration ─────────────────────────────────────────────────────
GROQ_API_KEY = os.getenv("GROQ_API_KEY", "")
GROQ_MODEL = os.getenv("GROQ_MODEL", "llama-3.3-70b-versatile")
GROQ_TEMPERATURE = float(os.getenv("GROQ_TEMPERATURE", "0.3"))
GROQ_MAX_TOKENS = int(os.getenv("GROQ_MAX_TOKENS", "4096"))

# ─── Simulation Defaults ────────────────────────────────────────────────────
SIMULATION_TIMESTEP = int(os.getenv("SIMULATION_TIMESTEP", "6"))  # timesteps/hour
MAX_OPTIMIZATION_LOOPS = int(os.getenv("MAX_OPTIMIZATION_LOOPS", "10"))

# Default comfort boundaries
COMFORT_TEMP_MIN = 20.0  # °C
COMFORT_TEMP_MAX = 26.0  # °C
COMFORT_HUMIDITY_MIN = 30.0  # %
COMFORT_HUMIDITY_MAX = 60.0  # %
COMFORT_PMV_MIN = -0.5
COMFORT_PMV_MAX = 0.5

# ─── Dashboard Configuration ────────────────────────────────────────────────
STREAMLIT_PORT = int(os.getenv("STREAMLIT_PORT", "8501"))

# ─── Logging Configuration ──────────────────────────────────────────────────
LOG_LEVEL = os.getenv("LOG_LEVEL", "INFO").upper()
LOG_FORMAT = "%(asctime)s | %(name)-25s | %(levelname)-8s | %(message)s"
LOG_DATE_FORMAT = "%Y-%m-%d %H:%M:%S"


def setup_logging(name: str = "eco_loop") -> logging.Logger:
    """
    Configure and return a logger instance with file and console handlers.
    
    Args:
        name: Logger name identifier.
        
    Returns:
        Configured logging.Logger instance.
    """
    logger = logging.getLogger(name)
    
    if logger.handlers:
        return logger
    
    logger.setLevel(getattr(logging, LOG_LEVEL, logging.INFO))
    
    # Console handler
    console_handler = logging.StreamHandler(sys.stdout)
    console_handler.setLevel(logging.INFO)
    console_formatter = logging.Formatter(LOG_FORMAT, datefmt=LOG_DATE_FORMAT)
    console_handler.setFormatter(console_formatter)
    logger.addHandler(console_handler)
    
    # File handler
    log_file = LOGS_DIR / f"{name}.log"
    file_handler = logging.FileHandler(str(log_file), encoding="utf-8")
    file_handler.setLevel(logging.DEBUG)
    file_formatter = logging.Formatter(LOG_FORMAT, datefmt=LOG_DATE_FORMAT)
    file_handler.setFormatter(file_formatter)
    logger.addHandler(file_handler)
    
    return logger


# ─── Validate Critical Configuration ────────────────────────────────────────
def validate_config() -> dict:
    """
    Validate configuration and return status report.
    
    Returns:
        Dictionary with validation results for each component.
    """
    status = {
        "groq_api_key": bool(GROQ_API_KEY and GROQ_API_KEY != "your_groq_api_key_here"),
        "energyplus_found": ENERGYPLUS_DIR is not None,
        "energyplus_exe": ENERGYPLUS_EXE is not None,
        "energyplus_dir": ENERGYPLUS_DIR or "Not found",
        "groq_model": GROQ_MODEL,
        "project_root": str(PROJECT_ROOT),
        "data_dir": str(DATA_DIR),
        "logs_dir": str(LOGS_DIR),
    }
    return status
