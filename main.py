import sys
import time
import math
import ctypes
from ctypes import wintypes
from enum import Enum

from PyQt6.QtWidgets import QApplication, QWidget, QMenu, QSystemTrayIcon, QStyle
from PyQt6.QtCore import Qt, QPoint, QTimer, QRectF
from PyQt6.QtGui import QPainter, QColor, QPen, QBrush, QPainterPath, QCursor, QAction

class LASTINPUTINFO(ctypes.Structure):
    _fields_ = [
        ("cbSize", wintypes.UINT),
        ("dwTime", wintypes.DWORD)
    ]

class PetState(Enum):
    IDLE = 1
    TRACKING = 2
    TYPING = 3
    YAWNING = 4
    SLEEPING = 5

class ActivityMonitor:
    def __init__(self):
        self.last_input_info = LASTINPUTINFO()
        self.last_input_info.cbSize = ctypes.sizeof(LASTINPUTINFO)

    def get_idle_time(self):
        if ctypes.windll.user32.GetLastInputInfo(ctypes.byref(self.last_input_info)):
            millis = ctypes.windll.kernel32.GetTickCount() - self.last_input_info.dwTime
            return millis / 1000.0
        return 0.0

class DesktopPet(QWidget):
    def __init__(self):
        super().__init__()
        
        self.monitor = ActivityMonitor()
        
        # State variables
        self.state = PetState.IDLE
        self.dragging = False
        self.drag_offset = QPoint()
        
        # Tracking variables
        self.last_mouse_pos = QCursor.pos()
        self.last_activity_was_mouse = False
        
        # Animation variables
        self.breathing_time = 0.0
        self.typing_bounce = 0.0
        self.color_hue = 160 # Minty green cute blob
        self.eye_x_offset = 0.0
        self.eye_y_offset = 0.0
        
        # Settings
        self.yawn_timeout = 5.0
        self.sleep_timeout = 8.0
        
        self.initUI()
        self.initTray()
        
        self.logic_timer = QTimer(self)
        self.logic_timer.timeout.connect(self.update_logic)
        self.logic_timer.start(30) # ~33 FPS for smooth eye tracking

    def initUI(self):
        self.setWindowFlags(
            Qt.WindowType.FramelessWindowHint |
            Qt.WindowType.WindowStaysOnTopHint |
            Qt.WindowType.Tool
        )
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)
        self.resize(150, 150)
        
        screen = QApplication.primaryScreen().geometry()
        self.move(screen.width() - 200, screen.height() - 250) # Bottom right corner by default
        self.show()

    def initTray(self):
        self.tray_icon = QSystemTrayIcon(self)
        icon = QApplication.style().standardIcon(QStyle.StandardPixmap.SP_ComputerIcon)
        self.tray_icon.setIcon(icon)
        
        tray_menu = QMenu()
        self.toggle_action = QAction("Hide Pet", self)
        self.toggle_action.triggered.connect(self.toggle_visibility)
        tray_menu.addAction(self.toggle_action)
        
        quit_action = QAction("Quit", self)
        quit_action.triggered.connect(self.quit_app)
        tray_menu.addAction(quit_action)
        
        self.tray_icon.setContextMenu(tray_menu)
        self.tray_icon.show()

    def quit_app(self):
        self.tray_icon.hide()
        QApplication.instance().quit()

    def toggle_visibility(self):
        if self.isVisible():
            self.hide()
            self.toggle_action.setText("Show Pet")
        else:
            self.show()
            self.toggle_action.setText("Hide Pet")

    def contextMenuEvent(self, event):
        menu = QMenu(self)
        
        hide_action = QAction("Hide", self)
        hide_action.triggered.connect(self.toggle_visibility)
        menu.addAction(hide_action)
        
        color_action = QAction("Change Color", self)
        color_action.triggered.connect(self.change_color)
        menu.addAction(color_action)
        
        quit_action = QAction("Quit", self)
        quit_action.triggered.connect(self.quit_app)
        menu.addAction(quit_action)
        
        menu.exec(event.globalPos())

    def change_color(self):
        self.color_hue = (self.color_hue + 50) % 360

    def update_logic(self):
        self.breathing_time += 0.1
        
        idle_time = self.monitor.get_idle_time()
        current_mouse = QCursor.pos()
        
        # Calculate eye tracking
        pet_center = self.geometry().center()
        dx = current_mouse.x() - pet_center.x()
        dy = current_mouse.y() - pet_center.y()
        dist = math.hypot(dx, dy)
        angle = math.atan2(dy, dx)
        
        # Max radius the pupil can move from center of eye
        max_offset = 8
        offset_dist = min(max_offset, dist / 15.0)
        self.eye_x_offset = math.cos(angle) * offset_dist
        self.eye_y_offset = math.sin(angle) * offset_dist
        
        # Typing vs Mouse tracking detection
        is_mouse_moving = current_mouse != self.last_mouse_pos
        self.last_mouse_pos = current_mouse
        
        target_state = self.state
        
        if self.dragging:
            target_state = PetState.IDLE
        else:
            if is_mouse_moving:
                target_state = PetState.TRACKING
                self.last_activity_was_mouse = True
                self.typing_bounce = 0.0
            elif idle_time < 0.1:
                if not self.last_activity_was_mouse:
                    target_state = PetState.TYPING
                else:
                    # After mouse stops, if idle resets but mouse is still, they started typing
                    target_state = PetState.TYPING
            else:
                self.last_activity_was_mouse = False
                self.typing_bounce = 0.0
                
                if idle_time > self.sleep_timeout:
                    target_state = PetState.SLEEPING
                elif idle_time > self.yawn_timeout:
                    target_state = PetState.YAWNING
                else:
                    target_state = PetState.IDLE
                    
        if target_state == PetState.TYPING:
            self.typing_bounce = abs(math.sin(self.breathing_time * 3)) * 12.0
            
        self.state = target_state
        self.update()

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        
        w = self.width()
        h = self.height()
        
        painter.translate(w / 2, h / 2)
        
        # Animations
        breath_scale = 1.0 + math.sin(self.breathing_time) * 0.02
        if self.state == PetState.SLEEPING:
            painter.scale(1.1, 0.8)
            painter.translate(0, 20)
        else:
            painter.scale(breath_scale, breath_scale)
            # Apply typing bounce
            if self.state == PetState.TYPING:
                painter.translate(0, -self.typing_bounce)
                # Squeeze slightly when bouncing up
                painter.scale(0.95, 1.05)
        
        # Base blob color
        base_color = QColor.fromHsv(self.color_hue, 160, 240)
        painter.setBrush(QBrush(base_color))
        painter.setPen(Qt.PenStyle.NoPen)
        
        # Draw Blob Body
        blob_path = QPainterPath()
        # Cute rounded bottom blob shape
        blob_path.moveTo(-40, 20)
        blob_path.cubicTo(-50, -40, 50, -40, 40, 20)
        blob_path.cubicTo(45, 50, -45, 50, -40, 20)
        painter.drawPath(blob_path)
        
        # Draw little antennae
        painter.setPen(QPen(QColor(100, 100, 100), 4, Qt.PenStyle.SolidLine, Qt.PenCapStyle.RoundCap))
        painter.drawLine(0, -35, 0, -55)
        painter.setPen(Qt.PenStyle.NoPen)
        # Antenna bulb glows when typing
        bulb_color = QColor(255, 50, 50) if self.state == PetState.TYPING else QColor(50, 200, 255)
        painter.setBrush(QBrush(bulb_color))
        painter.drawEllipse(-5, -60, 10, 10)
        
        # Eyes
        if self.state == PetState.SLEEPING or self.state == PetState.YAWNING:
            # Closed eyes (arcs)
            painter.setPen(QPen(QColor(30, 30, 30), 4, Qt.PenStyle.SolidLine, Qt.PenCapStyle.RoundCap))
            painter.setBrush(Qt.BrushStyle.NoBrush)
            painter.drawArc(-25, -5, 20, 10, 0, 180 * 16)
            painter.drawArc(5, -5, 20, 10, 0, 180 * 16)
        else:
            # Eye whites
            painter.setPen(Qt.PenStyle.NoPen)
            painter.setBrush(QBrush(QColor(255, 255, 255)))
            painter.drawEllipse(-25, -15, 20, 25)
            painter.drawEllipse(5, -15, 20, 25)
            
            # Pupils (tracking)
            painter.setBrush(QBrush(QColor(30, 30, 30)))
            pupil_r = 6
            painter.drawEllipse(-15 + int(self.eye_x_offset) - pupil_r//2, -2 + int(self.eye_y_offset) - pupil_r//2, pupil_r, pupil_r)
            painter.drawEllipse(15 + int(self.eye_x_offset) - pupil_r//2, -2 + int(self.eye_y_offset) - pupil_r//2, pupil_r, pupil_r)
            
        # Mouth
        painter.setPen(QPen(QColor(30, 30, 30), 3, Qt.PenStyle.SolidLine, Qt.PenCapStyle.RoundCap))
        painter.setBrush(Qt.BrushStyle.NoBrush)
        
        if self.state == PetState.YAWNING:
            painter.setBrush(QBrush(QColor(150, 50, 50)))
            painter.setPen(Qt.PenStyle.NoPen)
            painter.drawEllipse(-10, 15, 20, 25)
        elif self.state == PetState.TYPING:
            # Happy open mouth when typing
            painter.setBrush(QBrush(QColor(150, 50, 50)))
            painter.drawArc(-10, 10, 20, 15, 180 * 16, 180 * 16)
        elif self.state == PetState.SLEEPING:
            painter.drawLine(-5, 20, 5, 20)
        else:
            # Small smile
            painter.drawArc(-8, 12, 16, 10, 180 * 16, 180 * 16)
            
        # Zzzs
        if self.state == PetState.SLEEPING:
            painter.setPen(QPen(QColor(100, 150, 255), 3))
            z_offset = (self.breathing_time * 4) % 30
            painter.drawText(20 + int(z_offset), -20 - int(z_offset), "Z")
            painter.drawText(40 + int(z_offset*1.5), -30 - int(z_offset*1.5), "Z")

    def mousePressEvent(self, event):
        if event.button() == Qt.MouseButton.LeftButton:
            self.dragging = True
            self.drag_offset = event.globalPosition().toPoint() - self.frameGeometry().topLeft()
            event.accept()

    def mouseMoveEvent(self, event):
        if self.dragging:
            self.move(event.globalPosition().toPoint() - self.drag_offset)
            event.accept()

    def mouseReleaseEvent(self, event):
        if event.button() == Qt.MouseButton.LeftButton:
            self.dragging = False
            event.accept()

def main():
    app = QApplication(sys.argv)
    app.setQuitOnLastWindowClosed(False)
    pet = DesktopPet()
    sys.exit(app.exec())

if __name__ == '__main__':
    main()
