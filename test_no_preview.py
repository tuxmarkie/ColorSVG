import sys
import os
import vtracer
from PIL import Image

from PySide6.QtWidgets import QApplication, QFileDialog

app = QApplication(sys.argv)

print("Qt started", flush=True)

path, _ = QFileDialog.getOpenFileName(
    None, "Choose image", os.path.expanduser("~/Desktop")
)

if not path:
    sys.exit()

print("Image selected", flush=True)

with Image.open(path) as image:
    image.convert("RGB").save("/tmp/test-input.png")

print("Image prepared", flush=True)

vtracer.convert_image_to_svg_py(
    "/tmp/test-input.png",
    "/tmp/test-output.svg"
)

print("SVG conversion successful", flush=True)
print("Test completed", flush=True)
