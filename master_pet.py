import sys
from PyQt6.QtWidgets import QApplication, QMenu
from PyQt6.QtGui import QAction, QColor
from sprite_pet import SpriteCompanion

class MasterPet(SpriteCompanion):
    def __init__(self):
        super().__init__()
        
    def contextMenuEvent(self, event):
        menu = QMenu(self)
        
        skins_menu = menu.addMenu("Change Pet")
        
        # Actions
        classic = QAction("Classic White", self)
        classic.triggered.connect(lambda: self.change_skin(None, 1.0))
        skins_menu.addAction(classic)
        
        golden = QAction("Golden Retriever", self)
        golden.triggered.connect(lambda: self.change_skin(QColor(255, 200, 50), 1.0))
        skins_menu.addAction(golden)
        
        cyber = QAction("Cyber Cyan", self)
        cyber.triggered.connect(lambda: self.change_skin(QColor(0, 255, 255), 1.0))
        skins_menu.addAction(cyber)
        
        shadow = QAction("Shadow Pet", self)
        shadow.triggered.connect(lambda: self.change_skin(QColor(50, 50, 50), 1.0))
        skins_menu.addAction(shadow)
        
        ghost = QAction("Ghost Pet", self)
        ghost.triggered.connect(lambda: self.change_skin(QColor(150, 50, 255), 0.7))
        skins_menu.addAction(ghost)
        
        menu.addSeparator()
        
        quit_action = QAction("Quit", self)
        quit_action.triggered.connect(QApplication.instance().quit)
        menu.addAction(quit_action)
        
        menu.exec(event.globalPos())

if __name__ == '__main__':
    app = QApplication(sys.argv)
    app.setQuitOnLastWindowClosed(False)
    pet = MasterPet()
    sys.exit(app.exec())
