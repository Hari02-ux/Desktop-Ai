"""
Nova AI Assistant — App Launcher Module
Launch and close desktop applications by name.
"""

import os
import subprocess
import psutil
from utils.logger import logger


# Common app-name → executable mapping for Windows
APP_MAP = {
    "whatsapp": "whatsapp:",
    "spotify": "spotify:",
    "instagram": "instagram:",
    "telegram": "telegram:",
    "calculator": "calc.exe",
    "calc": "calc.exe",
    "notepad": "notepad.exe",
    "paint": "mspaint.exe",
    "settings": "ms-settings:",
    "camera": "microsoft.windows.camera:",
    "photos": "microsoft.photos:",
    "store": "ms-windows-store:",
    "weather": "bingweather:",
    "vs code": "code",
    "chrome": "chrome.exe",
    "explorer": "explorer.exe",
    "file explorer": "explorer.exe",
    "file manager": "explorer.exe",
    "task manager": "taskmgr.exe",
    "control panel": "control.exe",
    "terminal": "wt.exe",
    "cmd": "cmd.exe",
    "command prompt": "cmd.exe",
    "powershell": "powershell.exe",
    "spotify": "spotify.exe",
    "discord": "discord.exe",
    "teams": "teams.exe",
    "slack": "slack.exe",
    "steam": "steam.exe",
    "vs code": "code",
    "vscode": "code",
    "visual studio code": "code",
    "snipping tool": "snippingtool.exe",
    "camera": "microsoft.windows.camera:",
    "photos": "microsoft.photos:",
    "clock": "ms-clock:",
    "maps": "bingmaps:",
    "store": "ms-windows-store:",
    "mail": "outlookmail:",
    "calendar": "outlookcal:",
    "xbox": "xbox:",
    "weather": "bingweather:",
}


class AppLauncher:
    """Launch and close desktop applications."""

    def launch(self, app_name: str) -> str:
        """Open an application by friendly name, scanning Start Menu if needed."""
        key = app_name.lower().strip()
        
        # 1. Check hardcoded map first
        exe = APP_MAP.get(key)
        if exe:
            return self._start(exe, app_name)

        # 2. Scan Start Menu for shortcuts
        logger.info(f"Scanning Start Menu for {app_name}...")
        found_path = self._find_in_start_menu(key)
        if found_path:
            return self._start(found_path, app_name)

        # 3. Try direct execution
        return self._start(key, app_name)

    def _find_in_start_menu(self, name: str) -> str | None:
        """Search for .lnk files in Windows Start Menu folders."""
        search_paths = [
            os.path.join(os.environ["ProgramData"], "Microsoft", "Windows", "Start Menu", "Programs"),
            os.path.join(os.environ["AppData"], "Microsoft", "Windows", "Start Menu", "Programs"),
        ]
        
        for p in search_paths:
            if not os.path.exists(p):
                continue
            for root, dirs, files in os.walk(p):
                for f in files:
                    if f.lower().endswith(".lnk") and name in f.lower():
                        return os.path.join(root, f)
        return None

    def _start(self, target: str, display_name: str) -> str:
        """Start a process, shortcut, or protocol URI."""
        try:
            os.startfile(target)
            logger.info(f"Launched {display_name} ({target})")
            return f"🚀 Opening **{display_name}**…"
        except Exception as e:
            # Fallback to subprocess if startfile fails
            try:
                subprocess.Popen(target, shell=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
                return f"🚀 Opening **{display_name}**…"
            except Exception:
                logger.error(f"Launch {display_name} failed: {e}")
                return f"Could not open **{display_name}**. Try saying its full name."
