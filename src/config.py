"""
Configuration module for Zycus AI Support Agent.
Loads environment variables, centralizes file paths, model parameters,
and deterministic hyperparameters.
"""
import os
from pathlib import Path
from dotenv import load_dotenv

# Load environment variables from .env if present
load_dotenv(override=True)

# Base Paths
PROJECT_ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = PROJECT_ROOT / "data"
KB_DIR = DATA_DIR / "knowledge-base"
ACCOUNTS_PATH = DATA_DIR / "accounts.json"
TICKETS_PATH = DATA_DIR / "tickets.json"
EVALS_DIR = PROJECT_ROOT / "evals"
TEST_CASES_PATH = EVALS_DIR / "test_cases.json"
EVAL_REPORT_PATH = PROJECT_ROOT / "eval_report.json"

# LLM Configuration
LLM_PROVIDER = os.getenv("LLM_PROVIDER", "openai").lower()
LLM_API_KEY = os.getenv("LLM_API_KEY", "").strip()
LLM_MODEL = os.getenv("LLM_MODEL", "gpt-4o-mini")
LLM_BASE_URL = os.getenv("LLM_BASE_URL", "https://api.openai.com/v1")

try:
    LLM_TEMPERATURE = float(os.getenv("LLM_TEMPERATURE", "0.0"))
except ValueError:
    LLM_TEMPERATURE = 0.0

LLM_SEED = 42
LLM_TIMEOUT_SECONDS = 30

# Retrieval Configuration
TOP_K_KB_DOCS = 3
BM25_K1 = 1.5
BM25_B = 0.75

# Account Health Configuration
ACCOUNT_HEALTH_DAYS_WINDOW = 90
