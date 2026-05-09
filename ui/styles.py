"""
Nova AI Assistant — QSS Styles
Dark glassmorphism theme for the entire application.
"""

from config import Config

C = Config  # shorthand


def get_stylesheet() -> str:
    """Return the complete application stylesheet."""
    return f"""
    /* ═══════════════════════════════════════════════════════
       GLOBAL
       ═══════════════════════════════════════════════════════ */

    * {{
        font-family: 'Segoe UI Variable', 'Segoe UI', 'Arial', sans-serif;
        color: {C.TEXT_PRIMARY};
    }}

    QMainWindow, QWidget#CentralWidget {{
        background-color: {C.BG_DARK};
    }}

    /* ═══════════════════════════════════════════════════════
       SIDEBAR
       ═══════════════════════════════════════════════════════ */

    QWidget#Sidebar {{
        background-color: {C.BG_SURFACE};
        border-right: 1px solid {C.BORDER};
    }}

    QPushButton#SidebarButton {{
        background: transparent;
        border: none;
        border-radius: 14px;
        padding: 10px;
        font-size: 20px;
        color: {C.TEXT_SECONDARY};
        margin: 4px 8px;
    }}
    QPushButton#SidebarButton:hover {{
        background-color: {C.BG_CARD};
        color: {C.ACCENT};
    }}
    QPushButton#SidebarButtonActive {{
        background-color: rgba(0, 245, 255, 0.08);
        border: none;
        border-radius: 14px;
        padding: 10px;
        font-size: 20px;
        color: {C.ACCENT};
        margin: 4px 8px;
    }}

    /* ═══════════════════════════════════════════════════════
       TITLE BAR
       ═══════════════════════════════════════════════════════ */

    QWidget#TitleBar {{
        background-color: {C.BG_SURFACE};
        border-bottom: 1px solid {C.BORDER};
    }}

    QPushButton#TitleBarButton {{
        background: transparent;
        border: none;
        border-radius: 8px;
        color: {C.TEXT_SECONDARY};
        font-size: 12px;
    }}
    QPushButton#TitleBarButton:hover {{
        background-color: {C.BG_CARD};
        color: {C.TEXT_PRIMARY};
    }}

    QPushButton#CloseButton {{
        background: transparent;
        border: none;
        border-radius: 8px;
        color: {C.TEXT_SECONDARY};
    }}
    QPushButton#CloseButton:hover {{
        background-color: #E81123;
        color: white;
    }}

    QLabel#TitleLabel {{
        font-size: 14px;
        font-weight: 700;
        color: {C.TEXT_PRIMARY};
        letter-spacing: 0.5px;
    }}

    /* ═══════════════════════════════════════════════════════
       CHAT AREA
       ═══════════════════════════════════════════════════════ */

    QScrollArea#ChatScroll {{
        background: transparent;
        border: none;
    }}

    QWidget#ChatContainer {{
        background: transparent;
    }}

    QLabel#WelcomeTitle {{
        font-size: 32px;
        font-weight: 800;
        color: {C.TEXT_PRIMARY};
        margin-top: 20px;
    }}

    QLabel#WelcomeSubtitle {{
        font-size: 15px;
        color: {C.TEXT_SECONDARY};
        margin-bottom: 30px;
    }}

    /* ── Chat Bubbles ────────────────────────────────────── */

    QFrame#UserBubble {{
        background-color: {C.BG_CARD};
        border: 1px solid {C.BORDER_LIGHT};
        border-radius: 20px;
        border-bottom-right-radius: 4px;
        padding: 14px 20px;
    }}
    QFrame#UserBubble QLabel {{
        color: {C.TEXT_PRIMARY};
        font-size: 14px;
        line-height: 1.6;
    }}

    QFrame#AssistantBubble {{
        background-color: {C.BG_SURFACE};
        border: 1px solid {C.BORDER};
        border-radius: 20px;
        border-bottom-left-radius: 4px;
        padding: 14px 20px;
    }}
    QFrame#AssistantBubble QLabel {{
        color: {C.TEXT_PRIMARY};
        font-size: 14px;
        line-height: 1.6;
    }}

    QLabel#BubbleTime {{
        font-size: 11px;
        color: {C.TEXT_MUTED};
        margin-top: 4px;
    }}

    QLabel#AssistantName {{
        font-size: 12px;
        font-weight: 800;
        color: {C.ACCENT};
        margin-bottom: 4px;
        text-transform: uppercase;
        letter-spacing: 1px;
    }}

    /* ═══════════════════════════════════════════════════════
       INPUT BAR
       ═══════════════════════════════════════════════════════ */

    QWidget#InputBar {{
        background-color: {C.BG_DARK};
        border-top: 1px solid {C.BORDER};
    }}

    QLineEdit#InputField {{
        background-color: {C.BG_INPUT};
        border: 1px solid {C.BORDER};
        border-radius: 24px;
        padding: 14px 24px;
        font-size: 15px;
        color: {C.TEXT_PRIMARY};
        selection-background-color: {C.ACCENT};
    }}
    QLineEdit#InputField:focus {{
        border-color: {C.ACCENT};
    }}

    QPushButton#SendButton {{
        background-color: {C.BG_CARD};
        border: 1px solid {C.BORDER};
        border-radius: 22px;
        font-size: 18px;
        color: {C.ACCENT};
    }}
    QPushButton#SendButton:hover {{
        background-color: {C.BG_ELEVATED};
        border-color: {C.ACCENT};
    }}

    /* ═══════════════════════════════════════════════════════
       SCROLL BARS
       ═══════════════════════════════════════════════════════ */

    QScrollBar:vertical {{
        background: transparent;
        width: 4px;
    }}
    QScrollBar::handle:vertical {{
        background: {C.BORDER_LIGHT};
        border-radius: 2px;
    }}
    QScrollBar::handle:vertical:hover {{
        background: {C.ACCENT};
    }}
    QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {{
        height: 0px;
    }}
    """

