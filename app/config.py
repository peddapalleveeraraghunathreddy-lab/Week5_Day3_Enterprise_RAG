
import os
from pathlib import Path
from dotenv import load_dotenv

load_dotenv()

BASE_DIR = Path(__file__).resolve().parent.parent

DATA_DIR = BASE_DIR / "data"

PDF_DIR = DATA_DIR / "policies"
CSV_DIR = DATA_DIR / "csv"

HASH_FILE = DATA_DIR / "processed_hashes.json"

CHROMA_DIR = os.getenv(
    "CHROMA_DIR",
    str(DATA_DIR / "chroma")
)

COLLECTION_NAME = os.getenv(
    "COLLECTION_NAME",
    "enterprise_documents"
)

DATABASE_URL = os.getenv(
    "DATABASE_URL",
    "sqlite:///./data/database/enterprise_rag.db"
)

