import sys
import time
import math
import ctypes
from ctypes import wintypes
from enum import Enum
import os

from PyQt6.QtWidgets import QApplication, QWidget, QMenu, QSystemTrayIcon, QStyle
from PyQt6.QtCore import Qt, QPoint, QTimer, QRectF
from PyQt6.QtGui import QPainter, QCursor, QAction, QPixmap, QColor, QImage

class LASTINPUTINFO(ctypes.Structure):
    _fields_ = [("cbSize", wintypes.UINT), ("dwTime", wintypes.DWORD)]

class PetState(Enum):
    IDLE = 1
    TRACKING_W = 2
    TRACKING_E = 3
    TRACKING_N = 4
    TRACKING_S = 5
    TYPING = 6
    SLEEPING = 7

class ActivityMonitor:
    def __init__(self):
        self.last_input_info = LASTINPUTINFO()
        self.last_input_info.cbSize = ctypes.sizeof(LASTINPUTINFO)

    def get_idle_time(self):
        if ctypes.windll.user32.GetLastInputInfo(ctypes.byref(self.last_input_info)):
            return (ctypes.windll.kernel32.GetTickCount() - self.last_input_info.dwTime) / 1000.0
        return 0.0

class SpriteCompanion(QWidget):
    def __init__(self, tint_color: QColor = None, opacity: float = 1.0):
        super().__init__()
        self.tint_color = tint_color
        self.pet_opacity = opacity
        self.monitor = ActivityMonitor()
        self.state = PetState.IDLE
        self.dragging = False
        self.drag_offset = QPoint()
        
        self.last_mouse_pos = QCursor.pos()
        self.frame_index = 0
        self.anim_tick = 0
        
        self.sprites = {}
        self.load_assets()
        
        self.initUI()
        self.initTray()
        
        self.logic_timer = QTimer(self)
        self.logic_timer.timeout.connect(self.update_logic)
        self.logic_timer.start(100) # 10 FPS for retro feel
        
    def change_skin(self, tint_color, opacity=1.0):
        self.tint_color = tint_color
        self.pet_opacity = opacity
        self.setWindowOpacity(opacity)
        self.load_assets()
        self.update()
        
    def extract_frames(self, sheet, coords):
        frames = []
        for (col, row) in coords:
            # coords are given as negative integers from oneko.js, convert to positive
            c = abs(col)
            r = abs(row)
            frame = sheet.copy(c * 32, r * 32, 32, 32)
            # scale up pixel art sharply
            frame = frame.scaled(64, 64, Qt.AspectRatioMode.KeepAspectRatio, Qt.TransformationMode.FastTransformation)
            frames.append(frame)
        return frames
        
    def load_assets(self):
        base = os.path.dirname(os.path.abspath(__file__))
        path = os.path.join(base, "assets", "oneko.gif")
        if os.path.exists(path):
            sheet = QPixmap(path)
            
            # Recolor Engine
            if self.tint_color:
                img = sheet.toImage().convertToFormat(QImage.Format.Format_ARGB32)
                target_rgb = self.tint_color.rgb()
                for y in range(img.height()):
                    for x in range(img.width()):
                        pixel = img.pixel(x, y)
                        # Check for white fur (RGB 255, 255, 255)
                        if (pixel & 0xFFFFFF) == 0xFFFFFF:
                            # Keep alpha, replace RGB
                            alpha = pixel & 0xFF000000
                            img.setPixel(x, y, alpha | (target_rgb & 0xFFFFFF))
                sheet = QPixmap.fromImage(img)
            
            # Match the oneko.js sprite map
            self.sprites[PetState.IDLE] = self.extract_frames(sheet, [[-3, -3]])
            self.sprites[PetState.SLEEPING] = self.extract_frames(sheet, [[-2, 0], [-2, -1]])
            self.sprites[PetState.TYPING] = self.extract_frames(sheet, [[-5, 0], [-6, 0], [-7, 0]]) # scratch self for typing
            
            self.sprites[PetState.TRACKING_N] = self.extract_frames(sheet, [[-1, -2], [-1, -3]])
            self.sprites[PetState.TRACKING_S] = self.extract_frames(sheet, [[-6, -3], [-7, -2]])
            self.sprites[PetState.TRACKING_E] = self.extract_frames(sheet, [[-3, 0], [-3, -1]])
            self.sprites[PetState.TRACKING_W] = self.extract_frames(sheet, [[-4, -2], [-4, -3]])
        else:
            print(f"Warning: Missing {path}")

    def initUI(self):
        self.setWindowFlags(Qt.WindowType.FramelessWindowHint | Qt.WindowType.WindowStaysOnTopHint | Qt.WindowType.Tool)
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)
        self.setWindowOpacity(self.pet_opacity)
        self.resize(64, 64)
        screen = QApplication.primaryScreen().geometry()
        self.move(screen.width() - 200, screen.height() - 200)
        self.show()

    def initTray(self):
        self.tray_icon = QSystemTrayIcon(self)
        self.tray_icon.setIcon(QApplication.style().standardIcon(QStyle.StandardPixmap.SP_ComputerIcon))
        menu = QMenu()
        quit_action = QAction("Quit", self)
        quit_action.triggered.connect(QApplication.instance().quit)
        menu.addAction(quit_action)
        self.tray_icon.setContextMenu(menu)
        self.tray_icon.show()

    def update_logic(self):
        self.anim_tick += 1
        
        idle = self.monitor.get_idle_time()
        cur_mouse = QCursor.pos()
        
        dx = cur_mouse.x() - self.geometry().center().x()
        dy = cur_mouse.y() - self.geometry().center().y()
        
        is_moving = cur_mouse != self.last_mouse_pos
        self.last_mouse_pos = cur_mouse
        
        if self.dragging: 
            self.state = PetState.IDLE
        elif is_moving:
            # Determine direction
            if abs(dx) > abs(dy):
                self.state = PetState.TRACKING_E if dx > 0 else PetState.TRACKING_W
            else:
                self.state = PetState.TRACKING_S if dy > 0 else PetState.TRACKING_N
        elif idle < 0.1: 
            self.state = PetState.TYPING
        else:
            if idle > 8: self.state = PetState.SLEEPING
            else: self.state = PetState.IDLE
            
        self.update()

    def paintEvent(self, event):
        painter = QPainter(self)
        frames = self.sprites.get(self.state, [])
        if frames:
            frame = frames[self.anim_tick % len(frames)]
            painter.drawPixmap(0, 0, frame)

    def mousePressEvent(self, e):
        if e.button() == Qt.MouseButton.LeftButton:
            self.dragging = True
            self.drag_offset = e.globalPosition().toPoint() - self.frameGeometry().topLeft()
            e.accept()
    def mouseMoveEvent(self, e):
        if self.dragging:
            self.move(e.globalPosition().toPoint() - self.drag_offset)
            e.accept()
    def mouseReleaseEvent(self, e):
        if e.button() == Qt.MouseButton.LeftButton:
            self.dragging = False
            e.accept()
            
    def contextMenuEvent(self, event):
        menu = QMenu(self)
        quit_action = QAction("Quit", self)
        quit_action.triggered.connect(QApplication.instance().quit)
        menu.addAction(quit_action)
        menu.exec(event.globalPos())

if __name__ == '__main__':
    app = QApplication(sys.argv)
    app.setQuitOnLastWindowClosed(False)
    pet = SpriteCompanion()
    sys.exit(app.exec())
