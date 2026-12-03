"""Application configuration settings"""
import os
from pathlib import Path

# Base paths
BASE_DIR = Path(__file__).parent.parent
DATA_DIR = BASE_DIR / "data"
ASSETS_DIR = BASE_DIR / "assets"

# App settings
APP_TITLE = "Voice Data Assistant"
APP_ICON = "🎤"
APP_DESCRIPTION = "Talk to your data naturally"

# Voice settings
VOICE_ENABLED = True
VOICE_LANGUAGE = "en-US"
VOICE_RATE = 150
VOICE_VOLUME = 0.9

# UI settings
THEME = "light"
PRIMARY_COLOR = "#2E86AB"
SECONDARY_COLOR = "#A23B72"
ACCENT_COLOR = "#F18F01"
SUCCESS_COLOR = "#C73E1D"

# Data settings
SUPPORTED_FORMATS = [".csv", ".xlsx", ".xls", ".json"]
MAX_FILE_SIZE_MB = 50
DEFAULT_SAMPLE_ROWS = 10

# Accessibility
LARGE_FONT_MODE = False
HIGH_CONTRAST_MODE = False
VOICE_FEEDBACK = True
COLOR_PALETTE = [PRIMARY_COLOR, SECONDARY_COLOR, ACCENT_COLOR, SUCCESS_COLOR]