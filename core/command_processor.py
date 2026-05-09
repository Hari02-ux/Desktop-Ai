"""
Nova AI Assistant — Command Processor
Routes natural-language commands to the appropriate system module.
"""

import re
from datetime import datetime
from PyQt6.QtCore import QObject, pyqtSignal
from utils.logger import logger


class CommandProcessor(QObject):
    """Parses user input and dispatches to system modules."""

    command_executed = pyqtSignal(str, str)  # (action_type, result)

    def __init__(self):
        super().__init__()
        from modules.system_control import SystemControl
        from modules.app_launcher import AppLauncher
        from modules.file_manager import FileManager
        from modules.web_browser import WebBrowser

        self.system = SystemControl()
        self.launcher = AppLauncher()
        self.files = FileManager()
        self.web = WebBrowser()

    def process(self, command: str) -> tuple:
        """
        Attempt to match *command* to a known action.

        Returns
        -------
        (True, response_str)  — if a command was matched and executed
        (False, "")           — if no command matched (pass to AI)
        """
        cmd = command.lower().strip()

        # ── Time / Date ──────────────────────────────────────
        if any(w in cmd for w in ["what time", "current time", "tell me the time", "what's the time"]):
            t = datetime.now().strftime("%I:%M %p")
            return True, f"⏰ The current time is **{t}**."

        if any(w in cmd for w in ["what date", "today's date", "what's the date", "what day"]):
            d = datetime.now().strftime("%A, %B %d, %Y")
            return True, f"📅 Today is **{d}**."

        # ── Open application / website ───────────────────────
        m = re.search(r"\b(?:open|launch|start|run)\s+(.+)", cmd)
        if m:
            target = m.group(1).strip()
            
            # Smart Website Detection
            common_sites = {
                "youtube": "https://youtube.com",
                "google": "https://google.com",
                "facebook": "https://facebook.com",
                "gmail": "https://gmail.com",
                "github": "https://github.com",
                "twitter": "https://twitter.com",
                "instagram": "https://instagram.com",
                "whatsapp": "https://web.whatsapp.com",
                "chatgpt": "https://chat.openai.com",
            }
            
            if target in common_sites:
                return True, self.web.open_url(common_sites[target])
                
            # Check if it looks like a URL
            if any(w in target for w in [".com", ".org", ".net", ".io", "http", "www", ".in"]):
                return True, self.web.open_url(target)
            return True, self.launcher.launch(target)

        # ── Media Control ────────────────────────────────────
        if any(w in cmd for w in ["play", "pause", "resume", "stop music"]):
            import pyautogui
            pyautogui.press("playpause")
            return True, "⏯️ Toggled media play/pause."
            
        if "next" in cmd and "track" in cmd:
            import pyautogui
            pyautogui.press("nexttrack")
            return True, "⏭️ Skipped to next track."

        # ── Close application ────────────────────────────────
        m = re.search(r"\b(?:close|kill|stop|quit)\s+(.+)", cmd)
        if m:
            app = m.group(1).strip()
            return True, self.launcher.close(app)

        # ── Web search ───────────────────────────────────────
        m = re.search(r"\b(?:search|google|look up|find online|browse|web search)\s+(.+)", cmd)
        if m:
            query = m.group(1).strip()
            return True, self.web.search(query)

        # ── Volume ───────────────────────────────────────────
        if any(w in cmd for w in ["volume up", "increase volume", "louder"]):
            return True, self.system.volume_up()
        if any(w in cmd for w in ["volume down", "decrease volume", "quieter", "softer"]):
            return True, self.system.volume_down()
        if "mute" in cmd or "unmute" in cmd:
            return True, self.system.mute()

        # ── Screenshot ───────────────────────────────────────
        if any(w in cmd for w in ["screenshot", "screen capture", "capture screen", "print screen"]):
            return True, self.system.take_screenshot()

        # ── System info ──────────────────────────────────────
        if any(w in cmd for w in ["system info", "system status", "cpu", "ram", "memory usage", "disk"]):
            return True, self.system.get_system_info()

        # ── Battery ──────────────────────────────────────────
        if "battery" in cmd:
            return True, self.system.get_battery()

        # ── System power ─────────────────────────────────────
        if any(w in cmd for w in ["shutdown", "shut down"]):
            return True, "⚠️ Shutdown requested. Please use the system power menu to confirm."
        if any(w in cmd for w in ["restart", "reboot"]):
            return True, "⚠️ Restart requested. Please use the system power menu to confirm."
        if "lock" in cmd and "screen" in cmd:
            return True, self.system.lock_screen()
        if "sleep" in cmd:
            return True, self.system.sleep()

        # ── File listing ─────────────────────────────────────
        if any(w in cmd for w in ["list files", "show files", "list folder", "show folder", "open folder", "browse files"]):
            m2 = re.search(r"(?:in|at|from|of|path)?\s+(.+)", cmd)
            path = m2.group(1).strip() if m2 else None
            return True, self.files.list_files(path)

        # ── File search ──────────────────────────────────────
        m = re.search(r"(?:find file|search file|locate|find)\s+(.+)", cmd)
        if m:
            name = m.group(1).strip()
            root = None
            if "anywhere" in cmd or "everywhere" in cmd or "deep" in cmd:
                root = "C:\\"
                name = name.replace("anywhere", "").replace("everywhere", "").replace("deep", "").strip()
            return True, self.files.search(name, root=root)

        # ── Brightness ───────────────────────────────────────────
        if any(w in cmd for w in ["brightness up", "increase brightness", "brighter"]):
            return True, self.system.brightness_up()
        if any(w in cmd for w in ["brightness down", "decrease brightness", "dimmer"]):
            return True, self.system.brightness_down()

        # ── Notes ──────────────────────────────────────────────
        m = re.search(r"(?:note down|save note|write down|remember)\s+(.+)", cmd)
        if m:
            from modules.notes_manager import NotesManager
            return True, NotesManager().add_note(m.group(1).strip())
        
        if any(w in cmd for w in ["show my notes", "list notes", "what are my notes"]):
            from modules.notes_manager import NotesManager
            return True, NotesManager().list_notes()

        # ── System Settings ──────────────────────────────────
        if "wifi" in cmd or "wi-fi" in cmd:
            return True, self.launcher.launch("ms-settings:network-wifi")
        if "display" in cmd and "settings" in cmd:
            return True, self.launcher.launch("ms-settings:display")
        if "sound" in cmd and "settings" in cmd:
            return True, self.launcher.launch("ms-settings:sound")
        if "personalization" in cmd:
            return True, self.launcher.launch("ms-settings:personalization")
        
        # ── Weather ──────────────────────────────────────────
        m = re.search(r"\b(?:weather|temperature|forecast)(?:\s+in|\s+at)?\s+(.+)", cmd)
        if m:
            from modules.weather_manager import WeatherManager
            city = m.group(1).strip()
            return True, WeatherManager().get_weather(city)
        
        if "weather" in cmd:
            from modules.weather_manager import WeatherManager
            return True, WeatherManager().get_weather()

        # ── News / Jokes / Info ──────────────────────────────
        if "news" in cmd:
            from modules.info_manager import InfoManager
            return True, InfoManager().get_news()
            
        if "joke" in cmd:
            from modules.info_manager import InfoManager
            return True, InfoManager().get_joke()
            
        m = re.search(r"\b(?:who is|what is|tell me about|who was|what was)\s+(.+)", cmd)
        if m:
            from modules.info_manager import InfoManager
            return True, InfoManager().get_wikipedia(m.group(1).strip())

        # ── Calculator ───────────────────────────────────────
        m = re.search(r"(?:calculate|what is|compute)\s+([\d\+\-\*\/\.\s\(\)\%]+)", cmd)
        if m:
            try:
                expr = m.group(1).strip().replace("x", "*")
                # Basic safety check for eval
                if any(c.isalpha() for c in expr): raise ValueError()
                result = eval(expr)
                return True, f"🔢 **Calculation:** `{expr}` = **{result}**"
            except:
                pass # Fall through to other handlers

        # ── Not a recognized command ─────────────────────────
        return False, ""
