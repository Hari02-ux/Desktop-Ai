"""
Nova AI Assistant — Conversation Memory
Persists conversation history to JSON for context retention.
"""

import json
from datetime import datetime
from config import Config
from utils.logger import logger


class ConversationMemory:
    """Manages conversation history with persistence."""

    def __init__(self):
        self.history: list[dict] = []
        self.max_items = Config.MAX_MEMORY_ITEMS
        self._load()

    # ── Public API ───────────────────────────────────────────

    def add(self, role: str, content: str):
        """Add a message to history."""
        entry = {
            "role": role,
            "content": content,
            "timestamp": datetime.now().isoformat(),
        }
        self.history.append(entry)

        # Trim to max size
        if len(self.history) > self.max_items:
            self.history = self.history[-self.max_items :]

        self._save()

    def get_context(self, n: int = 10) -> list[dict]:
        """Return last *n* messages formatted for OpenAI API."""
        return [
            {"role": h["role"], "content": h["content"]}
            for h in self.history[-n:]
        ]

    def get_display_history(self) -> list[dict]:
        """Return full history for UI display."""
        return list(self.history)

    def clear(self):
        """Wipe conversation history."""
        self.history = []
        self._save()
        logger.info("Conversation memory cleared")

    # ── Persistence ──────────────────────────────────────────

    def _save(self):
        try:
            Config.ensure_dirs()
            with open(Config.MEMORY_FILE, "w", encoding="utf-8") as f:
                json.dump(self.history, f, indent=2, ensure_ascii=False)
        except Exception as e:
            logger.error(f"Failed to save memory: {e}")

    def _load(self):
        try:
            if Config.MEMORY_FILE.exists():
                with open(Config.MEMORY_FILE, "r", encoding="utf-8") as f:
                    self.history = json.load(f)
                logger.info(f"Loaded {len(self.history)} memory entries")
        except Exception as e:
            logger.error(f"Failed to load memory: {e}")
            self.history = []
