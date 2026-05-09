"""
Nova AI Assistant — Weather Manager
Fetches real-time weather data.
"""

import requests
from utils.logger import logger

class WeatherManager:
    """Fetches weather using wttr.in (free, no API key required)."""

    def get_weather(self, city: str = "") -> str:
        """Fetch weather for a city or current IP location."""
        try:
            # wttr.in format: ?format=3 gives a nice one-line emoji string
            # ?format=%C+%t+%w+%h gives Condition + Temp + Wind + Humidity
            location = city.replace(" ", "+") if city else ""
            url = f"https://wttr.in/{location}?format=%C+🌡️+%t+💧+%h+💨+%w"
            
            response = requests.get(url, timeout=5)
            if response.status_code == 200:
                data = response.text.strip()
                loc_name = city.capitalize() if city else "your location"
                return f"🌤️ **Weather for {loc_name}:**\n{data}"
            else:
                return "I couldn't reach the weather service right now. Please try again later."
        except Exception as e:
            logger.error(f"Weather fetch failed: {e}")
            return "Sorry, I had trouble checking the weather."
