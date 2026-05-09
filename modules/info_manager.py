"""
Nova AI Assistant — Info & Entertainment
News, Jokes, and Wikipedia summaries.
"""

import requests
from utils.logger import logger

class InfoManager:
    """Handles news, jokes, and Wikipedia."""

    def get_news(self) -> str:
        """Fetch top headlines via newsapi.org (free tier fallback)."""
        try:
            # Using a public RSS-to-JSON or similar free endpoint
            url = "https://ok.surf/api/v1/cors/news-feed"
            resp = requests.get(url, timeout=5)
            if resp.status_code == 200:
                data = resp.json()
                # Get first 5 US headlines
                headlines = data.get("US", [])[:5]
                if not headlines: return "I couldn't find any news right now."
                
                res = ["📰 **Top Headlines:**"]
                for i, h in enumerate(headlines):
                    res.append(f"{i+1}. {h['title']}")
                return "\n".join(res)
            return "News service is currently unavailable."
        except Exception as e:
            logger.error(f"News fetch failed: {e}")
            return "I couldn't fetch the news."

    def get_joke(self) -> str:
        """Fetch a random joke."""
        try:
            url = "https://official-joke-api.appspot.com/random_joke"
            resp = requests.get(url, timeout=5).json()
            return f"😄 **Joke Time:**\n\n{resp['setup']}\n\n... {resp['punchline']}!"
        except:
            return "Why did the AI cross the road? To get to the other... buffer!"

    def get_wikipedia(self, query: str) -> str:
        """Fetch a quick Wikipedia summary."""
        try:
            url = f"https://en.wikipedia.org/api/rest_v1/page/summary/{query.replace(' ', '_')}"
            resp = requests.get(url, timeout=5).json()
            if "extract" in resp:
                return f"📖 **Wikipedia: {resp['title']}**\n\n{resp['extract']}"
            return f"I couldn't find a Wikipedia page for '{query}'."
        except:
            return "I had trouble accessing Wikipedia."
