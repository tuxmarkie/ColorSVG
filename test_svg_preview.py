import sys
from PySide6.QtWidgets import QApplication, QMainWindow
from PySide6.QtSvgWidgets import QSvgWidget

app = QApplication(sys.argv)

window = QMainWindow()
window.setWindowTitle("ColourSVG Preview Test")

preview = QSvgWidget()
preview.load("/tmp/test-output.svg")

window.setCentralWidget(preview)
window.resize(700, 600)
window.show()

print("SVG preview loaded", flush=True)

sys.exit(app.exec())
