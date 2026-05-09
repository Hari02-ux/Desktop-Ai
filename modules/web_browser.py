"""
Nova AI Assistant — Web Browser Module
Open URLs and perform web searches.
"""

import webbrowser
from utils.logger import logger


class WebBrowser:
    """Web browsing operations."""

    def open_url(self, url: str) -> str:
        """Open a URL in the default browser."""
        try:
            if not url.startswith(("http://", "https://")):
                url = "https://" + url

            webbrowser.open(url)
            logger.info(f"Opened URL: {url}")
            return f"🌐 Opening **{url}** in your browser…"
        except Exception as e:
            logger.error(f"Open URL failed: {e}")
            return f"Could not open URL: {e}"

    def search(self, query: str) -> str:
        """Perform a Google search."""
        try:
            search_url = f"https://www.google.com/search?q={query.replace(' ', '+')}"
            webbrowser.open(search_url)
            logger.info(f"Web search: {query}")
            return f"🔍 Searching Google for **\"{query}\"**…"
        except Exception as e:
            logger.error(f"Web search failed: {e}")
            return f"Search failed: {e}"

    def open_youtube(self, query: str = "") -> str:
        """Open YouTube, optionally searching for something."""
        try:
            if query:
                url = f"https://www.youtube.com/results?search_query={query.replace(' ', '+')}"
            else:
                url = "https://www.youtube.com"

            webbrowser.open(url)
            return f"▶️ Opening YouTube" + (f" search for **\"{query}\"**…" if query else "…")
        except Exception as e:
            return f"Could not open YouTube: {e}"
