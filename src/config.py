"""Application-wide constants for the unit converter."""

from __future__ import annotations

from pathlib import Path


BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data"
ASSETS_DIR = BASE_DIR / "assets"

APP_TITLE = "DALI Unit Converter"
APP_SIZE = "1120x720"

PRIMARY_BG = "#0D0D0D"
SECONDARY_BG = "#111827"
PANEL_BG = "#151A28"
LIGHT_BG = "#F8FAFC"
LIGHT_PANEL_BG = "#FFFFFF"
VIOLET = "#7C3AED"
BLUE = "#00AAFF"
TEXT_MUTED = "#94A3B8"
TEXT_LIGHT = "#F8FAFC"
ERROR = "#EF4444"
SUCCESS = "#22C55E"

NUMERIC_FONT = ("JetBrains Mono", 22, "bold")
BODY_FONT = ("Inter", 14)
TITLE_FONT = ("JetBrains Mono", 26, "bold")

