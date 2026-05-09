"""
Nova AI Assistant — Custom UI Widgets
Animated mic button, waveform visualizer, chat bubbles, status indicators.
"""

import math
import random
from datetime import datetime

from PyQt6.QtCore import (
    Qt, QTimer, QPropertyAnimation, QEasingCurve,
    pyqtProperty, QSize, QRectF, QPointF,
)
from PyQt6.QtGui import (
    QPainter, QColor, QPen, QBrush, QLinearGradient,
    QRadialGradient, QFont, QPainterPath,
)
from PyQt6.QtWidgets import (
    QWidget, QPushButton, QLabel, QFrame, QVBoxLayout,
    QHBoxLayout, QSizePolicy, QGraphicsDropShadowEffect,
)

from config import Config

C = Config


# ═════════════════════════════════════════════════════════════
#  ANIMATED MICROPHONE BUTTON
# ═════════════════════════════════════════════════════════════

class MicButton(QPushButton):
    """Animated circular microphone button with pulsing glow."""

    # States
    IDLE = 0
    LISTENING = 1
    PROCESSING = 2

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setFixedSize(64, 64)
        self.setCursor(Qt.CursorShape.PointingHandCursor)
        self.setToolTip("Click to speak  (or type below)")

        self._state = self.IDLE
        self._pulse = 0.0
        self._ring_opacity = 0.0
        self._phase = 0.0

        # Pulse animation timer
        self._timer = QTimer(self)
        self._timer.timeout.connect(self._tick)
        self._timer.start(33)  # ~30 fps

    # ── State management ─────────────────────────────────────

    def set_state(self, state: int):
        self._state = state
        self.update()

    # ── Animation tick ───────────────────────────────────────

    def _tick(self):
        self._phase += 0.08
        if self._state == self.LISTENING:
            self._pulse = 0.5 + 0.5 * math.sin(self._phase * 2)
            self._ring_opacity = 0.3 + 0.15 * math.sin(self._phase * 3)
        elif self._state == self.PROCESSING:
            self._pulse = 0.3 + 0.2 * math.sin(self._phase * 4)
            self._ring_opacity = 0.2
        else:
            self._pulse *= 0.92
            self._ring_opacity *= 0.92
        self.update()

    # ── Painting ─────────────────────────────────────────────

    def paintEvent(self, event):
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing)

        w, h = self.width(), self.height()
        cx, cy = w / 2, h / 2
        radius = 26

        # Outer glow rings (when active)
        if self._ring_opacity > 0.01:
            for i, r in enumerate([36, 42, 48]):
                alpha = int(self._ring_opacity * (80 - i * 25))
                if alpha > 0:
                    if self._state == self.LISTENING:
                        color = QColor(C.ACCENT)
                    elif self._state == self.PROCESSING:
                        color = QColor(C.PRIMARY_LIGHT)
                    else:
                        color = QColor(C.PRIMARY)
                    color.setAlpha(alpha)
                    p.setPen(QPen(color, 2))
                    p.setBrush(Qt.BrushStyle.NoBrush)
                    p.drawEllipse(QPointF(cx, cy), r + self._pulse * 4, r + self._pulse * 4)

        # Main circle
        grad = QRadialGradient(cx, cy - 8, radius + 4)
        if self._state == self.LISTENING:
            grad.setColorAt(0, QColor(C.ACCENT))
            grad.setColorAt(1, QColor("#00B8C2"))
        elif self._state == self.PROCESSING:
            grad.setColorAt(0, QColor(C.ACCENT))
            grad.setColorAt(1, QColor(C.PRIMARY_LIGHT))
        else:
            grad.setColorAt(0, QColor(C.PRIMARY_LIGHT))
            grad.setColorAt(1, QColor(C.PRIMARY_DARK))

        p.setPen(Qt.PenStyle.NoPen)
        p.setBrush(QBrush(grad))
        p.drawEllipse(QPointF(cx, cy), radius, radius)

        # Mic icon (drawn manually)
        p.setPen(Qt.PenStyle.NoPen)
        p.setBrush(QBrush(QColor("white")))

        # Mic body
        mic_w, mic_h = 7, 11
        mic_x = cx - mic_w / 2
        mic_y = cy - mic_h / 2 - 2
        path = QPainterPath()
        path.addRoundedRect(QRectF(mic_x, mic_y, mic_w, mic_h), 3.5, 3.5)
        p.drawPath(path)

        # Mic arc
        p.setPen(QPen(QColor("white"), 1.8))
        p.setBrush(Qt.BrushStyle.NoBrush)
        arc_rect = QRectF(cx - 9, cy - 9, 18, 18)
        p.drawArc(arc_rect, 210 * 16, 120 * 16)

        # Mic stand
        p.drawLine(QPointF(cx, cy + 9), QPointF(cx, cy + 13))
        p.drawLine(QPointF(cx - 4, cy + 13), QPointF(cx + 4, cy + 13))

        p.end()


# ═════════════════════════════════════════════════════════════
#  WAVEFORM VISUALIZER
# ═════════════════════════════════════════════════════════════

class WaveformWidget(QWidget):
    """Animated audio waveform bars."""

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setFixedHeight(40)
        self.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed)

        self._active = False
        self._bars = [0.0] * 32
        self._target_bars = [0.0] * 32
        self._phase = 0.0

        self._timer = QTimer(self)
        self._timer.timeout.connect(self._tick)
        self._timer.start(33)

    def set_active(self, active: bool):
        self._active = active
        if not active:
            self._target_bars = [0.0] * 32

    def _tick(self):
        self._phase += 0.1
        if self._active:
            for i in range(len(self._target_bars)):
                self._target_bars[i] = (
                    0.3 + 0.7 * abs(math.sin(self._phase + i * 0.4))
                    * random.uniform(0.5, 1.0)
                )

        # Smooth interpolation
        for i in range(len(self._bars)):
            self._bars[i] += (self._target_bars[i] - self._bars[i]) * 0.25

        self.update()

    def paintEvent(self, event):
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing)

        w = self.width()
        h = self.height()
        n = len(self._bars)
        bar_w = max(2, (w - (n - 1) * 2) / n)
        gap = 2

        for i, val in enumerate(self._bars):
            x = i * (bar_w + gap)
            bar_h = max(2, val * (h - 4))
            y = (h - bar_h) / 2

            # Gradient color per bar
            t = i / n
            color = QColor(C.ACCENT) if self._active else QColor(C.BORDER)
            if self._active:
                # Blend from accent to primary across bars
                r = int(QColor(C.ACCENT).red() * (1 - t) + QColor(C.PRIMARY_LIGHT).red() * t)
                g = int(QColor(C.ACCENT).green() * (1 - t) + QColor(C.PRIMARY_LIGHT).green() * t)
                b = int(QColor(C.ACCENT).blue() * (1 - t) + QColor(C.PRIMARY_LIGHT).blue() * t)
                color = QColor(r, g, b)
                color.setAlpha(180 + int(75 * val))

            p.setPen(Qt.PenStyle.NoPen)
            p.setBrush(QBrush(color))
            p.drawRoundedRect(QRectF(x, y, bar_w, bar_h), 2, 2)

        p.end()


# ═════════════════════════════════════════════════════════════
#  CHAT BUBBLES
# ═════════════════════════════════════════════════════════════

class ChatBubble(QFrame):
    """A single chat message bubble."""

    def __init__(self, text: str, is_user: bool, timestamp: str = "", parent=None):
        super().__init__(parent)
        self.setObjectName("UserBubble" if is_user else "AssistantBubble")
        self.setSizePolicy(QSizePolicy.Policy.Preferred, QSizePolicy.Policy.Minimum)
        self.setMaximumWidth(600)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(4)

        if not is_user:
            name_label = QLabel("✦ Nova")
            name_label.setObjectName("AssistantName")
            layout.addWidget(name_label)

        msg = QLabel(text)
        msg.setWordWrap(True)
        msg.setTextFormat(Qt.TextFormat.PlainText)
        msg.setSizePolicy(QSizePolicy.Policy.Preferred, QSizePolicy.Policy.Minimum)
        layout.addWidget(msg)

        if not timestamp:
            timestamp = datetime.now().strftime("%I:%M %p")
        time_label = QLabel(timestamp)
        time_label.setObjectName("BubbleTime")
        time_label.setAlignment(
            Qt.AlignmentFlag.AlignRight if is_user else Qt.AlignmentFlag.AlignLeft
        )
        layout.addWidget(time_label)


class ChatBubbleRow(QWidget):
    """Wraps a ChatBubble with proper alignment (left for assistant, right for user)."""

    def __init__(self, text: str, is_user: bool, parent=None):
        super().__init__(parent)
        layout = QHBoxLayout(self)
        layout.setContentsMargins(16, 4, 16, 4)

        bubble = ChatBubble(text, is_user)

        if is_user:
            layout.addStretch()
            layout.addWidget(bubble)
        else:
            layout.addWidget(bubble)
            layout.addStretch()


# ═════════════════════════════════════════════════════════════
#  STATUS INDICATOR
# ═════════════════════════════════════════════════════════════

class StatusIndicator(QWidget):
    """Small colored dot + text label for status display."""

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setFixedHeight(24)
        self._layout = QHBoxLayout(self)
        self._layout.setContentsMargins(8, 0, 8, 0)
        self._layout.setSpacing(6)

        self._dot = QLabel("●")
        self._dot.setObjectName("StatusDot")
        self._dot.setFixedWidth(12)
        self._label = QLabel("Ready")
        self._label.setObjectName("StatusLabel")

        self._layout.addWidget(self._dot)
        self._layout.addWidget(self._label)
        self._layout.addStretch()

        self.set_status("ready")

    def set_status(self, status: str, text: str = ""):
        """Set status: 'ready', 'listening', 'processing', 'error', 'speaking'."""
        colors = {
            "ready": (C.SUCCESS, "Ready"),
            "listening": (C.ACCENT, "Listening…"),
            "processing": (C.WARNING, "Processing…"),
            "speaking": (C.PRIMARY_LIGHT, "Speaking…"),
            "error": (C.ERROR, "Error"),
            "offline": (C.TEXT_MUTED, "Offline Mode"),
        }
        color, default_text = colors.get(status, (C.TEXT_MUTED, status))
        self._dot.setStyleSheet(f"color: {color}; font-size: 8px;")
        self._label.setText(text or default_text)


# ═════════════════════════════════════════════════════════════
#  QUICK ACTION BUTTON
# ═════════════════════════════════════════════════════════════

class QuickActionCard(QPushButton):
    """A suggestion/quick-action card button."""

    def __init__(self, icon: str, title: str, command: str, parent=None):
        super().__init__(parent)
        self.setObjectName("QuickAction")
        self.setText(f"{icon}  {title}")
        self.setCursor(Qt.CursorShape.PointingHandCursor)
        self.command = command
        self.setFixedHeight(48)


# ═════════════════════════════════════════════════════════════
#  ANIMATED LOGO
# ═════════════════════════════════════════════════════════════

class AnimatedLogo(QWidget):
    """Animated orbital logo for the welcome screen."""

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setFixedSize(120, 120)
        self._phase = 0.0

        self._timer = QTimer(self)
        self._timer.timeout.connect(self._tick)
        self._timer.start(33)

    def _tick(self):
        self._phase += 0.03
        self.update()

    def paintEvent(self, event):
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing)

        cx, cy = self.width() / 2, self.height() / 2

        # Outer rotating ring
        p.save()
        p.translate(cx, cy)
        p.rotate(math.degrees(self._phase))

        pen = QPen(QColor(C.ACCENT))
        pen.setWidth(2)
        p.setPen(pen)
        p.setBrush(Qt.BrushStyle.NoBrush)
        p.drawEllipse(QPointF(0, 0), 44, 44)

        # Orbital dots
        for i in range(3):
            angle = self._phase * 2 + i * (2 * math.pi / 3)
            dx = 44 * math.cos(angle)
            dy = 44 * math.sin(angle)
            dot_color = QColor(C.ACCENT)
            dot_color.setAlpha(200)
            p.setPen(Qt.PenStyle.NoPen)
            p.setBrush(QBrush(dot_color))
            p.drawEllipse(QPointF(dx, dy), 4, 4)

        p.restore()

        # Inner glow circle
        grad = QRadialGradient(cx, cy, 28)
        grad.setColorAt(0, QColor(C.ACCENT))
        grad.setColorAt(0.7, QColor(C.PRIMARY_LIGHT))
        grad.setColorAt(1, QColor(C.PRIMARY_DARK))
        p.setPen(Qt.PenStyle.NoPen)
        p.setBrush(QBrush(grad))
        p.drawEllipse(QPointF(cx, cy), 28, 28)

        # "N" letter
        p.setPen(QPen(QColor("white")))
        font = QFont("Segoe UI Variable", 24, QFont.Weight.Black)
        p.setFont(font)
        p.drawText(QRectF(0, 0, self.width(), self.height()),
                   Qt.AlignmentFlag.AlignCenter, "N")

        p.end()
