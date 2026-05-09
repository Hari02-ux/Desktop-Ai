"""
Nova AI Assistant — AI Engine
OpenAI integration with offline fallback for conversational AI.
"""

import threading
from PyQt6.QtCore import QObject, pyqtSignal
from config import Config
from core.memory import ConversationMemory
from utils.logger import logger


class AIEngine(QObject):
    """Conversational AI engine with OpenAI + offline fallback."""

    # ── Signals ──────────────────────────────────────────────
    response_ready = pyqtSignal(str)
    processing_started = pyqtSignal()
    processing_finished = pyqtSignal()
    error_occurred = pyqtSignal(str)

    def __init__(self):
        super().__init__()
        self.memory = ConversationMemory()
        self._openai_available = False
        self._client = None
        self._init_openai()

    # ── Initialization ───────────────────────────────────────

    def _init_openai(self):
        """Try to initialize OpenAI client."""
        try:
            if Config.OPENAI_API_KEY:
                import openai
                self._client = openai.OpenAI(api_key=Config.OPENAI_API_KEY)
                self._openai_available = True
                logger.info("OpenAI API initialized")
            else:
                logger.info("No OpenAI API key — running in offline mode")
        except ImportError:
            logger.info("openai package not installed — offline mode")
        except Exception as e:
            logger.error(f"OpenAI init error: {e}")

    # ── Public API ───────────────────────────────────────────

    def process(self, user_input: str):
        """Process user input and emit AI response (threaded)."""
        def _process():
            self.processing_started.emit()
            self.memory.add("user", user_input)

            try:
                if self._openai_available:
                    response = self._query_openai(user_input)
                else:
                    response = self._offline_response(user_input)

                self.memory.add("assistant", response)
                self.response_ready.emit(response)
            except Exception as e:
                logger.error(f"AI processing error: {e}")
                self.error_occurred.emit(str(e))
            finally:
                self.processing_finished.emit()

        thread = threading.Thread(target=_process, daemon=True)
        thread.start()

    # ── OpenAI ───────────────────────────────────────────────

    def _query_openai(self, user_input: str) -> str:
        """Query OpenAI API with conversation context."""
        messages = [{"role": "system", "content": Config.SYSTEM_PROMPT}]
        messages.extend(self.memory.get_context(10))

        response = self._client.chat.completions.create(
            model=Config.AI_MODEL,
            messages=messages,
            temperature=Config.AI_TEMPERATURE,
            max_tokens=Config.AI_MAX_TOKENS,
        )
        return response.choices[0].message.content

    # ── Offline Fallback ─────────────────────────────────────

    def _offline_response(self, user_input: str) -> str:
        """Simple pattern-matching responses for offline mode."""
        q = user_input.lower().strip()

        if any(w in q for w in ["hello", "hi ", "hey", "greetings"]):
            return "Hello! I'm Nova, your desktop assistant. How can I help you today?"

        if any(w in q for w in ["how are you", "what's up", "how do you do"]):
            return "I'm running smoothly! All systems operational. What can I do for you?"

        if any(w in q for w in ["thank", "thanks"]):
            return "You're welcome! Let me know if you need anything else."

        if any(w in q for w in ["bye", "goodbye", "exit", "quit"]):
            return "Goodbye! Have a great day! 👋"

        if "your name" in q or "who are you" in q:
            return ("I'm Nova — your AI-powered desktop assistant. "
                    "I can open apps, search the web, control your system, "
                    "and have conversations with you!")

        if "help" in q or "what can you do" in q:
            return (
                "Here's what I can do:\n\n"
                "🚀 **Open apps** — \"open chrome\", \"open notepad\"\n"
                "🔍 **Web search** — \"search Python tutorials\"\n"
                "🔊 **Volume** — \"volume up\", \"volume down\", \"mute\"\n"
                "📸 **Screenshot** — \"take a screenshot\"\n"
                "💻 **System info** — \"system status\", \"battery\"\n"
                "⏰ **Time/Date** — \"what time is it?\"\n"
                "📁 **Files** — \"list files in Documents\"\n\n"
                "Just speak or type your command!"
            )

        if any(w in q for w in ["joke", "funny"]):
            return "Why do programmers prefer dark mode? Because light attracts bugs! 🐛"

        if any(w in q for w in ["weather", "temperature"]):
            return ("I can't check live weather in offline mode. "
                    "Add an OpenAI API key for full capabilities!")

        return (
            f"I heard: \"{user_input}\"\n\n"
            "I'm currently in offline mode with basic command support. "
            "Set your OPENAI_API_KEY environment variable for full "
            "conversational AI capabilities.\n\n"
            "Type \"help\" to see what I can do!"
        )

    # ── Properties ───────────────────────────────────────────

    @property
    def is_online(self):
        return self._openai_available
