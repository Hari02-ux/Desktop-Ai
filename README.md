# Nova AI — Professional Desktop Assistant

A Jarvis/Cortana-style AI-powered desktop assistant for Windows with a premium glassmorphism UI, voice control, system automation, and conversational AI.

![Python](https://img.shields.io/badge/Python-3.10+-blue)
![PyQt6](https://img.shields.io/badge/UI-PyQt6-green)
![License](https://img.shields.io/badge/License-MIT-yellow)

---

## Features

- **Voice Control** — Speak commands using your microphone
- **Conversational AI** — OpenAI GPT integration (optional) with offline fallback
- **System Control** — Volume, screenshots, system info, power management
- **App Launcher** — Open/close 40+ apps by name
- **Web Search** — Google search and URL opening
- **File Manager** — List and search files
- **Premium UI** — Dark glassmorphism with animated waveforms and mic button
- **Conversation Memory** — Persists chat history across sessions

---

## Quick Start

### 1. Install Dependencies

```bash
pip install -r requirements.txt
```

### 2. Run the Assistant

```bash
python main.py
```

### 3. (Optional) Enable AI Mode

Set your OpenAI API key for full conversational AI:

```bash
set OPENAI_API_KEY=your-key-here   # Windows
python main.py
```

---

## Example Commands

| Command | Action |
|---------|--------|
| `what time is it` | Shows current time |
| `open chrome` | Launches Google Chrome |
| `open notepad` | Launches Notepad |
| `close chrome` | Closes Chrome |
| `search Python tutorials` | Google search |
| `volume up` / `volume down` | Adjust volume |
| `mute` | Toggle mute |
| `take a screenshot` | Saves screenshot |
| `system status` | CPU, RAM, disk usage |
| `battery` | Battery level |
| `list files in Documents` | Lists files |
| `find file report.pdf` | Searches for files |
| `help` | Shows all capabilities |

---

## Project Structure

```
DesktopAssistant/
├── main.py                  # Entry point
├── config.py                # Central configuration
├── requirements.txt         # Dependencies
├── core/
│   ├── voice_engine.py      # Speech recognition + TTS
│   ├── ai_engine.py         # OpenAI + offline AI
│   ├── command_processor.py # Command routing
│   └── memory.py            # Conversation persistence
├── modules/
│   ├── system_control.py    # Volume, screenshots, system info
│   ├── app_launcher.py      # Open/close applications
│   ├── file_manager.py      # File listing + search
│   └── web_browser.py       # URLs + Google search
├── ui/
│   ├── main_window.py       # Main window layout
│   ├── widgets.py           # Custom animated widgets
│   └── styles.py            # QSS glassmorphism theme
├── utils/
│   └── logger.py            # Logging setup
├── data/                    # Auto-created: memory, settings
└── logs/                    # Auto-created: daily logs
```

---

## Technology Stack

| Component | Technology |
|-----------|-----------|
| UI | PyQt6 |
| Speech-to-Text | SpeechRecognition (Google API) |
| Text-to-Speech | pyttsx3 |
| AI | OpenAI GPT (optional) |
| Desktop Automation | pyautogui |
| System Monitoring | psutil |
| Architecture | Modular, signal-based |

---

## License

MIT License — free for personal and commercial use.
