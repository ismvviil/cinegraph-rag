"""Settings loaded from backend/.env. The key is read here and nowhere else."""
import os
from pathlib import Path

from dotenv import load_dotenv

BACKEND_DIR = Path(__file__).resolve().parents[1]
load_dotenv(BACKEND_DIR / ".env")

GROQ_API_KEY = os.getenv("GROQ_API_KEY", "")
GROQ_MODEL = os.getenv("GROQ_MODEL", "openai/gpt-oss-120b")

# Only used by the RAGAS evaluation (Gemini is the judge that scores the answers).
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY", "")
