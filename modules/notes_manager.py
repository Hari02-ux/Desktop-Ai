"""
Nova AI Assistant — Notes Manager
Save and retrieve simple text notes.
"""

from pathlib import Path
from config import Config
from utils.logger import logger

class NotesManager:
    """Manages local text notes."""

    def __init__(self):
        self.notes_dir = Config.DATA_DIR / "notes"
        self.notes_dir.mkdir(exist_ok=True)

    def add_note(self, content: str) -> str:
        """Save a new note."""
        try:
            filename = f"note_{len(list(self.notes_dir.glob('*.txt'))) + 1}.txt"
            filepath = self.notes_dir / filename
            with open(filepath, "w", encoding="utf-8") as f:
                f.write(content)
            return f"📝 Note saved: \"{content[:30]}...\""
        except Exception as e:
            logger.error(f"Save note failed: {e}")
            return f"Could not save note: {e}"

    def list_notes(self) -> str:
        """List all saved notes."""
        try:
            notes = list(self.notes_dir.glob("*.txt"))
            if not notes:
                return "📝 You have no saved notes."
            
            res = ["📝 **Your Notes:**"]
            for i, p in enumerate(notes):
                with open(p, "r", encoding="utf-8") as f:
                    text = f.read().strip()
                res.append(f"{i+1}. {text[:60]}...")
            return "\n".join(res)
        except Exception as e:
            return f"Could not list notes: {e}"

    def clear_notes(self) -> str:
        """Delete all notes."""
        try:
            for p in self.notes_dir.glob("*.txt"):
                p.unlink()
            return "🗑️ All notes cleared."
        except Exception as e:
            return f"Could not clear notes: {e}"
