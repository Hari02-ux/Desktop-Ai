"""
Nova AI Assistant — System Control Module
Volume, screenshots, system info, power management.
"""

import subprocess
from datetime import datetime
from pathlib import Path
import psutil
from utils.logger import logger


class SystemControl:
    """Low-level system operations."""

    # ── Volume ───────────────────────────────────────────────

    def volume_up(self) -> str:
        try:
            import pyautogui
            pyautogui.press("volumeup", presses=5)
            return "🔊 Volume increased."
        except Exception as e:
            logger.error(f"Volume up failed: {e}")
            return f"Could not adjust volume: {e}"

    def volume_down(self) -> str:
        try:
            import pyautogui
            pyautogui.press("volumedown", presses=5)
            return "🔉 Volume decreased."
        except Exception as e:
            logger.error(f"Volume down failed: {e}")
            return f"Could not adjust volume: {e}"

    def mute(self) -> str:
        try:
            import pyautogui
            pyautogui.press("volumemute")
            return "🔇 Volume muted / unmuted."
        except Exception as e:
            logger.error(f"Mute toggle failed: {e}")
            return f"Could not toggle mute: {e}"

    # ── Screenshot ───────────────────────────────────────────

    def take_screenshot(self) -> str:
        try:
            import pyautogui
            screenshots_dir = Path.home() / "Pictures" / "Nova_Screenshots"
            screenshots_dir.mkdir(parents=True, exist_ok=True)
            filename = f"screenshot_{datetime.now().strftime('%Y%m%d_%H%M%S')}.png"
            filepath = screenshots_dir / filename
            screenshot = pyautogui.screenshot()
            screenshot.save(str(filepath))
            logger.info(f"Screenshot saved: {filepath}")
            return f"📸 Screenshot saved to:\n`{filepath}`"
        except Exception as e:
            logger.error(f"Screenshot failed: {e}")
            return f"Screenshot failed: {e}"

    # ── System Info ──────────────────────────────────────────

    def get_system_info(self) -> str:
        try:
            cpu = psutil.cpu_percent(interval=1)
            mem = psutil.virtual_memory()
            disk = psutil.disk_usage("/")
            boot_time = datetime.fromtimestamp(psutil.boot_time()).strftime("%Y-%m-%d %H:%M")

            cpu_bar = self._bar(cpu)
            mem_bar = self._bar(mem.percent)
            disk_bar = self._bar(disk.percent)

            return (
                f"💻 **Complete System Status**\n"
                f"──────────────────────\n"
                f"**CPU**  {cpu_bar}  {cpu:.1f}%\n"
                f"**RAM**  {mem_bar}  {mem.percent:.1f}%  "
                f"({mem.used // (1024**3):.1f} / {mem.total // (1024**3):.1f} GB)\n"
                f"**Disk** {disk_bar}  {disk.percent:.1f}%  "
                f"({disk.used // (1024**3):.0f} / {disk.total // (1024**3):.0f} GB)\n"
                f"**Booted** 🕒 {boot_time}\n"
                f"**OS**   🪟 Windows 64-bit"
            )
        except Exception as e:
            logger.error(f"System info failed: {e}")
            return f"Could not retrieve system info: {e}"

    def get_battery(self) -> str:
        try:
            battery = psutil.sensors_battery()
            if battery:
                icon = "🔌" if battery.power_plugged else "🔋"
                status = "Plugged in" if battery.power_plugged else "On battery"
                return f"{icon} **{status}** — {battery.percent}%"
            return "🖥️ No battery detected (desktop PC)."
        except Exception as e:
            return f"Battery info unavailable: {e}"

    # ── Power ────────────────────────────────────────────────

    def sleep(self) -> str:
        try:
            subprocess.run(
                ["rundll32.exe", "powrprof.dll,SetSuspendState", "0", "1", "0"],
                check=True,
            )
            return "💤 Putting system to sleep…"
        except Exception as e:
            return f"Sleep failed: {e}"

    def lock_screen(self) -> str:
        try:
            subprocess.run(["rundll32.exe", "user32.dll,LockWorkStation"], check=True)
            return "🔒 Screen locked."
        except Exception as e:
            return f"Lock failed: {e}"

    # ── Brightness ───────────────────────────────────────────

    def brightness_up(self) -> str:
        try:
            import screen_brightness_control as sbc
            current = sbc.get_brightness(display=0)[0]
            new = min(current + 10, 100)
            sbc.set_brightness(new, display=0)
            return f"☀️ Brightness increased to {new}%."
        except Exception as e:
            return f"Could not adjust brightness: {e}"

    def brightness_down(self) -> str:
        try:
            import screen_brightness_control as sbc
            current = sbc.get_brightness(display=0)[0]
            new = max(current - 10, 0)
            sbc.set_brightness(new, display=0)
            return f"🔅 Brightness decreased to {new}%."
        except Exception as e:
            return f"Could not adjust brightness: {e}"

    # ── Helpers ──────────────────────────────────────────────

    @staticmethod
    def _bar(percent: float, length: int = 10) -> str:
        """Return a text-based progress bar."""
        filled = int(length * percent / 100)
        return "█" * filled + "░" * (length - filled)
