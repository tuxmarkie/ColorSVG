import sys
import tempfile
import os

import vtracer
from PIL import Image
from PySide6.QtWidgets import QApplication, QFileDialog, QMessageBox

app = QApplication(sys.argv)

image_path, _ = QFileDialog.getOpenFileName(
    None,
    "Choose an image to test",
    os.path.expanduser("~/Desktop"),
    "Images (*.png *.jpg *.jpeg *.bmp *.webp)"
)

if not image_path:
    sys.exit()

print("Image selected:", image_path, flush=True)

try:
    with Image.open(image_path) as image:
        image.convert("RGB").save("/tmp/colour-test.png")

    print("Image normalised. Starting VTracer...", flush=True)

    vtracer.convert_image_to_svg_py(
        "/tmp/colour-test.png",
        "/tmp/colour-test.svg"
    )

    print("CONVERSION SUCCESSFUL", flush=True)

    QMessageBox.information(
        None, "Success", "The SVG was created successfully."
    )

except Exception as error:
    print("ERROR:", error, flush=True)
    QMessageBox.critical(None, "Error", str(error))
