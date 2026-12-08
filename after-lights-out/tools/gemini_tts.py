#!/usr/bin/env python3
"""Kept for older instructions: the Gemini voice tool now lives in tools/gemini_tts.py (shared with Forgelore)."""
import runpy, sys
from pathlib import Path

sys.argv[0] = str(Path(__file__).resolve().parents[2] / "tools" / "gemini_tts.py")
runpy.run_path(sys.argv[0], run_name="__main__")
