"""Loads application settings from the .env file in one place."""
import os
from dataclasses import dataclass
from pathlib import Path

from dotenv import load_dotenv

load_dotenv()

BASE_DIR = Path(__file__).resolve().parent.parent


@dataclass(frozen=True)
class Settings:
    google_api_key: str = os.getenv("GOOGLE_API_KEY", "")
    model_name: str = os.getenv("MODEL_NAME", "gemini-3.5-flash-lite")
    temperature: float = float(os.getenv("TEMPERATURE", "0.2"))
    max_workers: int = int(os.getenv("MAX_WORKERS", "2"))
    data_dir: Path = BASE_DIR / os.getenv("DATA_DIR", "data")
    output_dir: Path = BASE_DIR / os.getenv("OUTPUT_DIR", "output")


settings = Settings()