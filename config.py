"""
Nova AI Assistant — Configuration Module
Central configuration for all application settings.
"""

import os
from pathlib import Path


class Config:
    """Central configuration for Nova AI Assistant."""

    # ── Application ──────────────────────────────────────────────
    APP_NAME = "Nova AI"
    APP_VERSION = "1.0.0"
    APP_DESCRIPTION = "AI-Powered Desktop Assistant"

    # ── Paths ────────────────────────────────────────────────────
    BASE_DIR = Path(__file__).parent
    DATA_DIR = BASE_DIR / "data"
    LOGS_DIR = BASE_DIR / "logs"
    MEMORY_FILE = DATA_DIR / "conversation_memory.json"
    SETTINGS_FILE = DATA_DIR / "settings.json"
    TEMP_DIR = BASE_DIR / "temp"

    # ── Voice Engine ─────────────────────────────────────────────
    VOICE_RATE = 175
    VOICE_VOLUME = 1.0
    VOICE_ID = None          # None = system default
    WAKE_WORD = "hey nova"
    LISTEN_TIMEOUT = 5       # seconds to wait for speech start
    PHRASE_TIMEOUT = 10      # max seconds for a single phrase

    # ── AI Engine ────────────────────────────────────────────────
    OPENAI_API_KEY = os.getenv("OPENAI_API_KEY", "")
    AI_MODEL = "gpt-4o-mini"
    AI_TEMPERATURE = 0.7
    AI_MAX_TOKENS = 500
    SYSTEM_PROMPT = (
        "You are Nova, a professional AI desktop assistant. "
        "You help users with their computer tasks, answer questions, "
        "and have natural conversations. Be concise, helpful, and friendly. "
        "When the user asks you to perform a system action, respond with "
        "what you're doing and any relevant information."
    )

    # ── UI — Window ──────────────────────────────────────────────
    WINDOW_WIDTH = 1000
    WINDOW_HEIGHT = 650
    MIN_WIDTH = 800
    MIN_HEIGHT = 500

    # ── UI — Color Palette ───────────────────────────────────────
    PRIMARY = "#1A1A1D"
    PRIMARY_LIGHT = "#2D2D30"
    PRIMARY_DARK = "#0F0F10"
    ACCENT = "#00F5FF"
    ACCENT_GLOW = "#33F8FF"

    BG_DARK = "#0A0A0B"
    BG_SURFACE = "#121214"
    BG_CARD = "#18181B"
    BG_ELEVATED = "#202023"
    BG_INPUT = "#1C1C1F"

    TEXT_PRIMARY = "#FFFFFF"
    TEXT_SECONDARY = "#A1A1AA"
    TEXT_MUTED = "#52525B"

    BORDER = "#27272A"
    BORDER_LIGHT = "#3F3F46"

    SUCCESS = "#10B981"
    ERROR = "#EF4444"
    WARNING = "#F59E0B"

    # ── Performance ──────────────────────────────────────────────
    ANIMATION_DURATION = 300   # ms
    WAVEFORM_FPS = 30
    MAX_MEMORY_ITEMS = 100

    @classmethod
    def ensure_dirs(cls):
        """Create necessary directories if they don't exist."""
        cls.DATA_DIR.mkdir(exist_ok=True, parents=True)
        cls.LOGS_DIR.mkdir(exist_ok=True, parents=True)
        cls.TEMP_DIR.mkdir(exist_ok=True, parents=True)
