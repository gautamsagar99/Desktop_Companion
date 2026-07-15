import sys
from PyQt6.QtWidgets import QApplication
from PyQt6.QtGui import QColor
from sprite_pet import SpriteCompanion

if __name__ == '__main__':
    app = QApplication(sys.argv)
    app.setQuitOnLastWindowClosed(False)
    pet = SpriteCompanion(tint_color=QColor(255, 200, 50)) # Golden
    sys.exit(app.exec())
