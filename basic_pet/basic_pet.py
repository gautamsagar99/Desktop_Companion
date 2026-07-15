import sys
import random
import math
from PyQt6.QtWidgets import (
    QApplication, QWidget, QMenu, QSystemTrayIcon,
    QStyle
)
from PyQt6.QtCore import (
    Qt, QPoint, QTimer, QRectF
)
from PyQt6.QtGui import (
    QPainter, QColor, QPen, QBrush, QIcon, QPainterPath, QCursor, QAction
)

class DesktopPet(QWidget):
    def __init__(self):
        super().__init__()
        
        # State variables
        self.dragging = False
        self.drag_offset = QPoint()
        
        # Animation states
        self.blink_state = False
        self.jump_offset = 0
        self.color_hue = 200  # Starting with a nice blue
        self.is_happy = False
        
        self.breathing_time = 0.0
        
        self.initUI()
        self.initTray()
        
        # Timers
        self.idle_timer = QTimer(self)
        self.idle_timer.timeout.connect(self.idle_action)
        self.idle_timer.start(2000)  # Every 2 seconds it might do something
        
        self.anim_timer = QTimer(self)
        self.anim_timer.timeout.connect(self.update_animation)
        self.anim_timer.start(50)  # 20 FPS for smooth breathing/jumping
        

    def initUI(self):
        # Set window flags for transparent, frameless, always-on-top window
        self.setWindowFlags(
            Qt.WindowType.FramelessWindowHint |
            Qt.WindowType.WindowStaysOnTopHint |
            Qt.WindowType.Tool  # Tool hides it from the taskbar
        )
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)
        
        # Size of the pet widget
        self.resize(150, 150)
        
        # Initial position (center of screen)
        screen = QApplication.primaryScreen().geometry()
        self.move(
            (screen.width() - self.width()) // 2,
            (screen.height() - self.height()) // 2
        )
        self.show()

    def initTray(self):
        # Create a system tray icon
        self.tray_icon = QSystemTrayIcon(self)
        
        # We need an icon for the tray, we can use a standard one for now
        icon = QApplication.style().standardIcon(QStyle.StandardPixmap.SP_ComputerIcon)
        self.tray_icon.setIcon(icon)
        
        # Tray menu
        tray_menu = QMenu()
        
        self.toggle_action = QAction("Hide Pet", self)
        self.toggle_action.triggered.connect(self.toggle_visibility)
        tray_menu.addAction(self.toggle_action)
        
        quit_action = QAction("Quit", self)
        quit_action.triggered.connect(QApplication.instance().quit)
        tray_menu.addAction(quit_action)
        
        self.tray_icon.setContextMenu(tray_menu)
        self.tray_icon.show()

    def toggle_visibility(self):
        if self.isVisible():
            self.hide()
            self.toggle_action.setText("Show Pet")
        else:
            self.show()
            self.toggle_action.setText("Hide Pet")

    def contextMenuEvent(self, event):
        # Right-click menu on the pet itself
        menu = QMenu(self)
        
        hide_action = QAction("Hide (Use System Tray to unhide)", self)
        hide_action.triggered.connect(self.toggle_visibility)
        menu.addAction(hide_action)
        
        color_action = QAction("Change Color", self)
        color_action.triggered.connect(self.change_color)
        menu.addAction(color_action)
        
        quit_action = QAction("Quit", self)
        quit_action.triggered.connect(QApplication.instance().quit)
        menu.addAction(quit_action)
        
        menu.exec(event.globalPos())

    def change_color(self):
        self.color_hue = (self.color_hue + 60) % 360
        self.update()

    def idle_action(self):
        # Randomly choose an idle action
        action = random.choice(["blink", "look_around", "none", "none", "none"])
        
        if action == "blink":
            self.blink_state = True
            # Unblink after a short time
            QTimer.singleShot(150, self.unblink)
        elif action == "look_around":
            pass

    def unblink(self):
        self.blink_state = False
        self.update()
        
    def end_happy(self):
        self.is_happy = False
        self.update()

    def update_animation(self):
        # Breathing animation (slight scale or offset)
        self.breathing_time += 0.1
        
        # If happy, jump around
        if self.is_happy:
            self.jump_offset = int(math.sin(self.breathing_time * 5) * 10)
        else:
            self.jump_offset = 0
            
        self.update()

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        
        # Calculate dimensions
        w = self.width()
        h = self.height()
        
        # Breathing scale effect
        breath_scale = 1.0 + math.sin(self.breathing_time) * 0.02
        
        # Draw the body
        color = QColor.fromHsv(self.color_hue, 180, 240)
        painter.setBrush(QBrush(color))
        painter.setPen(Qt.PenStyle.NoPen)
        
        painter.translate(w / 2, h / 2)
        painter.scale(breath_scale, 1.0 if not self.is_happy else breath_scale)
        painter.translate(-w / 2, -h / 2 + self.jump_offset)
        
        # Draw Ears
        path_ears = QPainterPath()
        # Left ear
        path_ears.moveTo(35, 50)
        path_ears.lineTo(45, 20)
        path_ears.lineTo(65, 40)
        # Right ear
        path_ears.moveTo(85, 40)
        path_ears.lineTo(105, 20)
        path_ears.lineTo(115, 50)
        painter.drawPath(path_ears)
        
        # Draw the main body/head (Cat head is kinda rounded)
        rect = QRectF(25, 30, 100, 90)
        painter.drawRoundedRect(rect, 45, 45)
        
        # Draw Eyes
        painter.setBrush(QBrush(QColor(30, 30, 30)))
        if self.blink_state:
            # Draw blinking eyes (lines)
            painter.setPen(QPen(QColor(30, 30, 30), 4, Qt.PenStyle.SolidLine, Qt.PenCapStyle.RoundCap))
            painter.drawLine(45, 60, 60, 60)
            painter.drawLine(90, 60, 105, 60)
            painter.setPen(Qt.PenStyle.NoPen)
        else:
            if self.is_happy:
                # Happy eyes ^ ^
                painter.setPen(QPen(QColor(30, 30, 30), 4, Qt.PenStyle.SolidLine, Qt.PenCapStyle.RoundCap))
                
                path1 = QPainterPath()
                path1.moveTo(45, 65)
                path1.quadTo(52, 55, 60, 65)
                painter.drawPath(path1)
                
                path2 = QPainterPath()
                path2.moveTo(90, 65)
                path2.quadTo(97, 55, 105, 65)
                painter.drawPath(path2)
                painter.setPen(Qt.PenStyle.NoPen)
            else:
                # Normal eyes
                painter.drawEllipse(45, 55, 12, 16)
                painter.drawEllipse(93, 55, 12, 16)
                
                # Eye highlights
                painter.setBrush(QBrush(QColor(255, 255, 255)))
                painter.drawEllipse(49, 58, 4, 4)
                painter.drawEllipse(97, 58, 4, 4)
                painter.setPen(Qt.PenStyle.NoPen)
        
        # Draw Nose
        painter.setBrush(QBrush(QColor(250, 150, 150))) # Pink nose
        painter.drawEllipse(70, 68, 10, 6)
        
        # Draw Mouth (w shape)
        painter.setPen(QPen(QColor(30, 30, 30), 3, Qt.PenStyle.SolidLine, Qt.PenCapStyle.RoundCap))
        painter.setBrush(Qt.BrushStyle.NoBrush)
        if self.is_happy:
            # Open mouth below the W
            painter.setBrush(QBrush(QColor(220, 100, 100)))
            painter.setPen(Qt.PenStyle.NoPen)
            painter.drawEllipse(65, 78, 20, 20)
            painter.setBrush(Qt.BrushStyle.NoBrush)
            painter.setPen(QPen(QColor(30, 30, 30), 3, Qt.PenStyle.SolidLine, Qt.PenCapStyle.RoundCap))
            
        mouth_path = QPainterPath()
        mouth_path.moveTo(65, 75)
        mouth_path.quadTo(70, 82, 75, 75)
        mouth_path.quadTo(80, 82, 85, 75)
        painter.drawPath(mouth_path)

        # Draw Whiskers
        painter.setPen(QPen(QColor(50, 50, 50), 2, Qt.PenStyle.SolidLine, Qt.PenCapStyle.RoundCap))
        # Left whiskers
        painter.drawLine(35, 65, 15, 60)
        painter.drawLine(35, 70, 10, 70)
        painter.drawLine(35, 75, 15, 80)
        # Right whiskers
        painter.drawLine(115, 65, 135, 60)
        painter.drawLine(115, 70, 140, 70)
        painter.drawLine(115, 75, 135, 80)
            
        painter.resetTransform()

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
            
    def mouseDoubleClickEvent(self, event):
        if event.button() == Qt.MouseButton.LeftButton:
            self.is_happy = True
            # Stay happy for 2 seconds
            QTimer.singleShot(2000, self.end_happy)
            event.accept()

def main():
    app = QApplication(sys.argv)
    
    # We must ensure the app doesn't quit when the last window is closed 
    # (if we hide it, we want it to stay running in tray)
    app.setQuitOnLastWindowClosed(False)
    
    pet = DesktopPet()
    sys.exit(app.exec())

if __name__ == '__main__':
    main()
