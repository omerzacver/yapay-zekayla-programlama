"""Ortak ayarlar."""
import os
from pathlib import Path

KOK = Path(__file__).resolve().parent
CIKTI = KOK / "output"
LOG_DOSYASI = KOK / "logs" / "islem_gecmisi.csv"
MODEL = os.getenv("GEMINI_MODEL", "gemini-3.8-flash")
SINIR = 20_000
DILLER = {".py": "Python", ".java": "Java", ".cpp": "C++"}
HARIC = {".git", ".venv", "node_modules", "output", "__pycache__", "logs"}
