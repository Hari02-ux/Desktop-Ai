"""
Nova AI Assistant — Main Window
Frameless window with sidebar, chat area, and input bar.
"""

from PyQt6.QtCore import Qt, QPoint, QTimer, QSize
from PyQt6.QtGui import QIcon, QFont, QColor, QShortcut, QKeySequence
from PyQt6.QtWidgets import (
    QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QLabel, QPushButton, QLineEdit, QScrollArea,
    QFrame, QSizePolicy, QSystemTrayIcon, QMenu,
    QApplication, QSpacerItem, QGridLayout,
)

from config import Config
from ui.widgets import (
    MicButton, WaveformWidget, ChatBubbleRow,
    StatusIndicator, QuickActionCard, AnimatedLogo,
)

C = Config


class MainWindow(QMainWindow):
    """The primary application window."""

    def __init__(self):
        super().__init__()

        # ── Window setup ─────────────────────────────────────
        self.setWindowTitle(f"{C.APP_NAME} — {C.APP_DESCRIPTION}")
        self.setMinimumSize(C.MIN_WIDTH, C.MIN_HEIGHT)
        self.resize(C.WINDOW_WIDTH, C.WINDOW_HEIGHT)

        # Remove default frame for custom title bar
        self.setWindowFlags(
            Qt.WindowType.FramelessWindowHint | Qt.WindowType.Window
        )
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground, False)

        # Dragging state
        self._drag_pos = None

        # Build UI
        self._build_ui()

    # ═════════════════════════════════════════════════════════
    #  UI CONSTRUCTION
    # ═════════════════════════════════════════════════════════

    def _build_ui(self):
        central = QWidget()
        central.setObjectName("CentralWidget")
        self.setCentralWidget(central)

        root = QVBoxLayout(central)
        root.setContentsMargins(0, 0, 0, 0)
        root.setSpacing(0)

        # ── Title bar ────────────────────────────────────────
        root.addWidget(self._create_title_bar())

        # ── Body (sidebar + content) ─────────────────────────
        body = QHBoxLayout()
        body.setContentsMargins(0, 0, 0, 0)
        body.setSpacing(0)
        body.addWidget(self._create_sidebar())
        body.addWidget(self._create_content_area(), 1)
        root.addLayout(body, 1)

    # ─────────────────────────────────────────────────────────
    #  TITLE BAR
    # ─────────────────────────────────────────────────────────

    def _create_title_bar(self) -> QWidget:
        bar = QWidget()
        bar.setObjectName("TitleBar")
        bar.setFixedHeight(44)

        layout = QHBoxLayout(bar)
        layout.setContentsMargins(16, 0, 8, 0)
        layout.setSpacing(10)

        # App icon + name
        icon_label = QLabel("✦")
        icon_label.setStyleSheet(f"color: {C.ACCENT}; font-size: 18px;")
        layout.addWidget(icon_label)

        title = QLabel(C.APP_NAME)
        title.setObjectName("TitleLabel")
        layout.addWidget(title)

        version = QLabel(f"v{C.APP_VERSION}")
        version.setObjectName("VersionLabel")
        layout.addWidget(version)

        layout.addStretch()

        # Status
        self.status_indicator = StatusIndicator()
        layout.addWidget(self.status_indicator)

        layout.addStretch()

        # Window buttons
        for text, name, slot in [
            ("─", "TitleBarButton", self.showMinimized),
            ("□", "TitleBarButton", self._toggle_maximize),
            ("✕", "CloseButton", self.close),
        ]:
            btn = QPushButton(text)
            btn.setObjectName(name)
            btn.setFixedSize(36, 28)
            btn.clicked.connect(slot)
            layout.addWidget(btn)

        return bar

    # ─────────────────────────────────────────────────────────
    #  SIDEBAR
    # ─────────────────────────────────────────────────────────

    def _create_sidebar(self) -> QWidget:
        sidebar = QWidget()
        sidebar.setObjectName("Sidebar")
        sidebar.setFixedWidth(68)

        layout = QVBoxLayout(sidebar)
        layout.setContentsMargins(8, 16, 8, 16)
        layout.setSpacing(8)
        layout.setAlignment(Qt.AlignmentFlag.AlignTop)

        # Sidebar icon buttons
        buttons = [
            ("💬", "Chat", "chat"),
            ("⚙️", "Settings", "settings"),
        ]

        self._sidebar_buttons = {}
        for icon, tooltip, key in buttons:
            btn = QPushButton(icon)
            btn.setObjectName("SidebarButton")
            btn.setToolTip(tooltip)
            btn.setFixedSize(48, 48)
            btn.setCursor(Qt.CursorShape.PointingHandCursor)
            btn.clicked.connect(lambda checked, k=key: self._on_sidebar_click(k))
            layout.addWidget(btn, alignment=Qt.AlignmentFlag.AlignCenter)
            self._sidebar_buttons[key] = btn

        # Mark chat as active
        self._sidebar_buttons["chat"].setObjectName("SidebarButtonActive")

        layout.addStretch()

        # Bottom: mic availability indicator
        mic_status = QLabel("🎙️")
        mic_status.setAlignment(Qt.AlignmentFlag.AlignCenter)
        mic_status.setToolTip("Microphone")
        mic_status.setStyleSheet(f"font-size: 18px; color: {C.TEXT_MUTED};")
        self._mic_status_label = mic_status
        layout.addWidget(mic_status, alignment=Qt.AlignmentFlag.AlignCenter)

        return sidebar

    # ─────────────────────────────────────────────────────────
    #  CONTENT AREA
    # ─────────────────────────────────────────────────────────

    def _create_content_area(self) -> QWidget:
        content = QWidget()
        layout = QVBoxLayout(content)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)

        # Chat scroll area
        self.chat_scroll = QScrollArea()
        self.chat_scroll.setObjectName("ChatScroll")
        self.chat_scroll.setWidgetResizable(True)
        self.chat_scroll.setHorizontalScrollBarPolicy(
            Qt.ScrollBarPolicy.ScrollBarAlwaysOff
        )

        self.chat_container = QWidget()
        self.chat_container.setObjectName("ChatContainer")
        self.chat_layout = QVBoxLayout(self.chat_container)
        self.chat_layout.setContentsMargins(20, 20, 20, 20)
        self.chat_layout.setSpacing(8)
        self.chat_layout.setAlignment(Qt.AlignmentFlag.AlignTop)

        # Welcome screen
        self._add_welcome_screen()

        self.chat_scroll.setWidget(self.chat_container)
        layout.addWidget(self.chat_scroll, 1)

        # Waveform
        self.waveform = WaveformWidget()
        layout.addWidget(self.waveform)

        # Input bar
        layout.addWidget(self._create_input_bar())

        return content

    def _add_welcome_screen(self):
        """Add the initial welcome content with logo and quick actions."""
        # Spacer to center vertically
        self.chat_layout.addStretch()

        # Logo
        logo_container = QWidget()
        logo_layout = QHBoxLayout(logo_container)
        logo_layout.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self._logo = AnimatedLogo()
        logo_layout.addWidget(self._logo)
        self.chat_layout.addWidget(logo_container)

        # Welcome text
        title = QLabel(f"Welcome to {C.APP_NAME}")
        title.setObjectName("WelcomeTitle")
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.chat_layout.addWidget(title)

        subtitle = QLabel(
            "Your AI-powered desktop assistant.\n"
            "Speak, type, or click a quick action below to get started."
        )
        subtitle.setObjectName("WelcomeSubtitle")
        subtitle.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.chat_layout.addWidget(subtitle)

        self.chat_layout.addStretch()

        # Track welcome widgets for removal
        self._welcome_widgets = [logo_container, title, subtitle]

    # ─────────────────────────────────────────────────────────
    #  INPUT BAR
    # ─────────────────────────────────────────────────────────

    def _create_input_bar(self) -> QWidget:
        bar = QWidget()
        bar.setObjectName("InputBar")
        bar.setFixedHeight(76)

        layout = QHBoxLayout(bar)
        layout.setContentsMargins(32, 12, 32, 20)
        layout.setSpacing(16)

        # Mic button
        self.mic_button = MicButton()
        self.mic_button.clicked.connect(self._on_mic_click)
        layout.addWidget(self.mic_button)

        # Text input
        self.input_field = QLineEdit()
        self.input_field.setObjectName("InputField")
        self.input_field.setPlaceholderText("Type a command or ask a question…")
        self.input_field.returnPressed.connect(self._on_send)
        layout.addWidget(self.input_field, 1)

        # Send button
        self.send_button = QPushButton("➤")
        self.send_button.setObjectName("SendButton")
        self.send_button.setFixedSize(44, 44)
        self.send_button.setCursor(Qt.CursorShape.PointingHandCursor)
        self.send_button.clicked.connect(self._on_send)
        layout.addWidget(self.send_button)

        return bar

    # ═════════════════════════════════════════════════════════
    #  PUBLIC API — called by main.py
    # ═════════════════════════════════════════════════════════

    def add_message(self, text: str, is_user: bool):
        """Add a chat bubble to the conversation."""
        # Remove welcome screen on first message
        if hasattr(self, "_welcome_widgets") and self._welcome_widgets:
            self._clear_welcome()

        row = ChatBubbleRow(text, is_user)
        self.chat_layout.addWidget(row)

        # Auto-scroll to bottom
        QTimer.singleShot(50, self._scroll_to_bottom)

    def set_listening(self, active: bool):
        """Update UI for listening state."""
        self.mic_button.set_state(MicButton.LISTENING if active else MicButton.IDLE)
        self.waveform.set_active(active)
        if active:
            self.status_indicator.set_status("listening")
        else:
            self.status_indicator.set_status("ready")

    def set_processing(self, active: bool):
        """Update UI for AI processing state."""
        if active:
            self.mic_button.set_state(MicButton.PROCESSING)
            self.status_indicator.set_status("processing")
        else:
            self.mic_button.set_state(MicButton.IDLE)
            self.status_indicator.set_status("ready")

    def set_speaking(self, active: bool):
        """Update UI for speaking state."""
        if active:
            self.status_indicator.set_status("speaking")
            self.waveform.set_active(True)
        else:
            self.status_indicator.set_status("ready")
            self.waveform.set_active(False)

    def set_mic_available(self, available: bool):
        """Update mic availability indicator."""
        if available:
            self._mic_status_label.setStyleSheet(f"font-size: 18px; color: {C.SUCCESS};")
            self._mic_status_label.setToolTip("Microphone available")
        else:
            self._mic_status_label.setStyleSheet(f"font-size: 18px; color: {C.ERROR};")
            self._mic_status_label.setToolTip("No microphone detected")

    def set_ai_mode(self, online: bool):
        """Show online/offline AI mode."""
        if not online:
            self.status_indicator.set_status("offline")

    # ═════════════════════════════════════════════════════════
    #  CALLBACKS — wired in main.py
    # ═════════════════════════════════════════════════════════

    # These will be overridden / connected externally
    on_user_input = None   # callable(str)
    on_mic_clicked = None  # callable()

    def _on_send(self):
        text = self.input_field.text().strip()
        if text and self.on_user_input:
            self.on_user_input(text)
            self.input_field.clear()

    def _on_mic_click(self):
        if self.on_mic_clicked:
            self.on_mic_clicked()

    def _on_quick_action(self, command: str):
        if command.endswith(" "):
            # Partial command — put in input for user to complete
            self.input_field.setText(command)
            self.input_field.setFocus()
        elif self.on_user_input:
            self.on_user_input(command)

    def _on_sidebar_click(self, key: str):
        """Handle sidebar button clicks."""
        # Reset all buttons
        for k, btn in self._sidebar_buttons.items():
            btn.setObjectName("SidebarButton")
            btn.setStyle(btn.style())  # force re-style

        # Activate clicked
        self._sidebar_buttons[key].setObjectName("SidebarButtonActive")
        self._sidebar_buttons[key].setStyle(self._sidebar_buttons[key].style())

        # Execute sidebar commands
        commands = {
            "apps": "help",
            "search": "search ",
            "files": "list files",
            "system": "system status",
        }
        if key in commands:
            cmd = commands[key]
            if cmd.endswith(" "):
                self.input_field.setText(cmd)
                self.input_field.setFocus()
            elif self.on_user_input:
                self.on_user_input(cmd)

    # ═════════════════════════════════════════════════════════
    #  HELPERS
    # ═════════════════════════════════════════════════════════

    def _clear_welcome(self):
        """Remove welcome screen widgets."""
        # Remove all items from chat layout
        while self.chat_layout.count():
            item = self.chat_layout.takeAt(0)
            w = item.widget()
            if w:
                w.deleteLater()
            elif item.layout():
                self._clear_layout(item.layout())

        self._welcome_widgets = []

    @staticmethod
    def _clear_layout(layout):
        while layout.count():
            item = layout.takeAt(0)
            w = item.widget()
            if w:
                w.deleteLater()
            elif item.layout():
                MainWindow._clear_layout(item.layout())

    def _scroll_to_bottom(self):
        sb = self.chat_scroll.verticalScrollBar()
        sb.setValue(sb.maximum())

    def _toggle_maximize(self):
        if self.isMaximized():
            self.showNormal()
        else:
            self.showMaximized()

    # ── Frameless window dragging ────────────────────────────

    def mousePressEvent(self, event):
        if event.button() == Qt.MouseButton.LeftButton:
            # Only drag from title bar area (top 44px)
            if event.position().y() < 44:
                self._drag_pos = event.globalPosition().toPoint() - self.frameGeometry().topLeft()
                event.accept()

    def mouseMoveEvent(self, event):
        if self._drag_pos and event.buttons() & Qt.MouseButton.LeftButton:
            self.move(event.globalPosition().toPoint() - self._drag_pos)
            event.accept()

    def mouseReleaseEvent(self, event):
        self._drag_pos = None

    def mouseDoubleClickEvent(self, event):
        if event.position().y() < 44:
            self._toggle_maximize()
