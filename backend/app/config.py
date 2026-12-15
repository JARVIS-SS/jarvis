from __future__ import annotations

import os
from pathlib import Path

from dotenv import load_dotenv

load_dotenv(Path(__file__).resolve().parents[2] / '.env')

# Keep provider credentials on the backend only. Gemini is preferred when configured.
GEMINI_API_KEY = os.getenv('GEMINI_API_KEY', '').strip()
GEMINI_MODEL = os.getenv('GEMINI_MODEL', 'gemini-2.5-flash').strip()
OPENAI_API_KEY = os.getenv('OPENAI_API_KEY', '').strip()
MODEL_NAME = os.getenv('MODEL_NAME', 'gpt-4o-mini').strip()
