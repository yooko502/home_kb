import os
from pathlib import Path
from dotenv import load_dotenv

ROOT = Path(__file__).resolve().parents[2]
REPO = ROOT.parents[1]
load_dotenv(REPO / ".env.local")

DATA = ROOT / "data"
RUNS = ROOT / "runs"
DATABASE_URL = os.environ["DATABASE_URL"]
DEEPSEEK_API_KEY = os.environ["DEEPSEEK_API_KEY"]
GEMINI_API_KEY = os.environ["GEMINI_API_KEY"]

DEEPSEEK_MODEL = "deepseek-flash"
GEMINI_EMBEDDING_MODEL = "gemini-embedding-2"
