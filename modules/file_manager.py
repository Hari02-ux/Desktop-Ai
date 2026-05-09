"""
Nova AI Assistant — File Manager Module
List and search files on the local filesystem.
"""

import os
from pathlib import Path
from utils.logger import logger


class FileManager:
    """Basic file-system operations."""

    def list_files(self, path: str | None = None) -> str:
        """List files in a directory."""
        try:
            target = Path(path) if path else Path.home() / "Desktop"
            if not target.exists():
                return f"📁 Path not found: `{target}`"

            items = sorted(target.iterdir(), key=lambda p: (not p.is_dir(), p.name.lower()))
            if not items:
                return f"📁 **{target.name}** is empty."

            lines = [f"📁 **Contents of {target}**\n"]
            for item in items[:30]:  # Cap at 30 entries
                icon = "📂" if item.is_dir() else "📄"
                size = ""
                if item.is_file():
                    s = item.stat().st_size
                    if s < 1024:
                        size = f"  ({s} B)"
                    elif s < 1024 ** 2:
                        size = f"  ({s / 1024:.1f} KB)"
                    else:
                        size = f"  ({s / 1024 ** 2:.1f} MB)"
                lines.append(f"{icon} {item.name}{size}")

            if len(list(target.iterdir())) > 30:
                lines.append(f"\n… and {len(list(target.iterdir())) - 30} more items")

            return "\n".join(lines)

        except PermissionError:
            return "🔒 Permission denied for that directory."
        except Exception as e:
            logger.error(f"List files error: {e}")
            return f"Error listing files: {e}"

    def search(self, name: str, root: str | None = None) -> str:
        """Search for files matching *name* in the user's home directory."""
        try:
            search_root = Path(root) if root else Path.home()
            results = []
            name_lower = name.lower()

            for dirpath, dirnames, filenames in os.walk(search_root):
                # Skip hidden / system directories
                dirnames[:] = [
                    d for d in dirnames
                    if not d.startswith(".") and d not in {"node_modules", "__pycache__", ".git"}
                ]
                for fn in filenames:
                    if name_lower in fn.lower():
                        results.append(Path(dirpath) / fn)
                        if len(results) >= 15:
                            break
                if len(results) >= 15:
                    break

            if not results:
                return f"🔍 No files matching **\"{name}\"** found."

            lines = [f"🔍 **Found {len(results)} file(s) matching \"{name}\":**\n"]
            for p in results:
                lines.append(f"📄 `{p}`")

            return "\n".join(lines)

        except Exception as e:
            logger.error(f"File search error: {e}")
            return f"Search failed: {e}"
