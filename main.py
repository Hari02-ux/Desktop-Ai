"""
Nova AI — Professional Desktop Assistant
=========================================
Entry point: wires up UI, voice engine, AI engine, and command processor.

Usage:
    python main.py
"""

import sys
from PyQt6.QtWidgets import QApplication
from PyQt6.QtCore import Qt

from config import Config
from utils.logger import logger
from core.voice_engine import VoiceEngine
from core.ai_engine import AIEngine
from core.command_processor import CommandProcessor
from ui.main_window import MainWindow
from ui.styles import get_stylesheet


class NovaApp:
    """Application controller — connects all modules together."""

    def __init__(self):
        logger.info(f"Starting {Config.APP_NAME} v{Config.APP_VERSION}")
        Config.ensure_dirs()

        # ── Initialize engines ───────────────────────────────
        self.voice = VoiceEngine()
        self.ai = AIEngine()
        self.commands = CommandProcessor()

        # ── Initialize UI ────────────────────────────────────
        self.window = MainWindow()

        # ── Wire signals ─────────────────────────────────────
        self._connect_signals()

        # ── Show window ──────────────────────────────────────
        self.window.set_mic_available(self.voice.mic_available)
        self.window.set_ai_mode(self.ai.is_online)
        self.window.show()

        logger.info("Nova AI ready")

    # ═════════════════════════════════════════════════════════
    #  SIGNAL WIRING
    # ═════════════════════════════════════════════════════════

    def _connect_signals(self):
        """Connect all engine signals to UI handlers."""

        # UI → App
        self.window.on_user_input = self.handle_input
        self.window.on_mic_clicked = self.handle_mic

        # Voice engine → UI
        self.voice.listening_started.connect(
            lambda: self.window.set_listening(True)
        )
        self.voice.listening_stopped.connect(
            lambda: self.window.set_listening(False)
        )
        self.voice.speech_recognized.connect(self.handle_input)
        self.voice.wake_word_detected.connect(self.handle_mic)
        self.voice.speech_error.connect(self._on_speech_error)
        
        # Start background wake word detection
        self.voice.start_wake_word_detection()
        self.voice.speaking_started.connect(
            lambda: self.window.set_speaking(True)
        )
        self.voice.speaking_finished.connect(
            lambda: self.window.set_speaking(False)
        )

        # AI engine → UI
        self.ai.processing_started.connect(
            lambda: self.window.set_processing(True)
        )
        self.ai.processing_finished.connect(
            lambda: self.window.set_processing(False)
        )
        self.ai.response_ready.connect(self._on_ai_response)
        self.ai.error_occurred.connect(self._on_ai_error)

    # ═════════════════════════════════════════════════════════
    #  INPUT HANDLING
    # ═════════════════════════════════════════════════════════

    def handle_input(self, text: str):
        """Process user input — try commands first, then AI."""
        if not text.strip():
            return

        logger.info(f"User: {text}")

        # Show user message in chat
        self.window.add_message(text, is_user=True)

        # Try command processor first
        is_command, response = self.commands.process(text)
        if is_command:
            logger.info(f"Command result: {response}")
            self.window.add_message(response, is_user=False)
            self.voice.speak(self._strip_markdown(response))
            return

        # Fall through to AI engine
        self.ai.process(text)

    def handle_mic(self):
        """Toggle microphone listening."""
        if self.voice.is_listening:
            logger.info("Mic already listening — ignored")
            return

        if not self.voice.mic_available:
            self.window.add_message(
                "🎙️ No microphone detected. Please use text input instead.",
                is_user=False,
            )
            return

        self.voice.listen()

    # ═════════════════════════════════════════════════════════
    #  RESPONSE HANDLERS
    # ═════════════════════════════════════════════════════════

    def _on_ai_response(self, response: str):
        logger.info(f"AI: {response}")
        self.window.add_message(response, is_user=False)
        self.voice.speak(self._strip_markdown(response))

    def _on_speech_error(self, error: str):
        logger.warning(f"Speech error: {error}")
        self.window.add_message(f"⚠️ {error}", is_user=False)
        self.window.set_listening(False)

    def _on_ai_error(self, error: str):
        logger.error(f"AI error: {error}")
        self.window.add_message(
            f"❌ AI Error: {error}\n\nTry a simpler command or check your API key.",
            is_user=False,
        )

    # ═════════════════════════════════════════════════════════
    #  HELPERS
    # ═════════════════════════════════════════════════════════

    @staticmethod
    def _strip_markdown(text: str) -> str:
        """Remove markdown formatting for TTS."""
        import re
        text = re.sub(r"\*\*(.+?)\*\*", r"\1", text)  # bold
        text = re.sub(r"\*(.+?)\*", r"\1", text)       # italic
        text = re.sub(r"`(.+?)`", r"\1", text)         # code
        text = text.replace("•", "").replace("█", "").replace("░", "")
        # Remove emojis for cleaner speech
        text = re.sub(
            r"[\U0001F300-\U0001F9FF\U00002702-\U000027B0\U0000FE00-\U0000FEFF]",
            "", text,
        )
        return text.strip()


# ═════════════════════════════════════════════════════════════
#  ENTRY POINT
# ═════════════════════════════════════════════════════════════

def main():
    app = QApplication(sys.argv)
    app.setApplicationName(Config.APP_NAME)
    app.setApplicationVersion(Config.APP_VERSION)

    # Apply global stylesheet
    app.setStyleSheet(get_stylesheet())

    # High-DPI support
    app.setHighDpiScaleFactorRoundingPolicy(
        Qt.HighDpiScaleFactorRoundingPolicy.PassThrough
    )

    # Create and run
    nova = NovaApp()

    sys.exit(app.exec())


if __name__ == "__main__":
    main()
