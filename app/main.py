# ColorSVG - Image to SVG Converter
# Copyright (C) 2026 Mark Griffiths <tuxmarkie@gmail.com>
#
# This program is free software: you can redistribute it and/or modify
# it under the terms of the GNU General Public License as published by
# the Free Software Foundation, either version 3 of the License, or
# (at your option) any later version.
#
# This program is distributed in the hope that it will be useful,
# but WITHOUT ANY WARRANTY; without even the implied warranty of
# MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE. See the
# GNU General Public License for more details.
#
# You should have received a copy of the GNU General Public License
# along with this program. If not, see <https://www.gnu.org/licenses/>.

import os
import sys
import tempfile
import shutil

import vtracer
from PIL import Image, ImageFilter, ImageEnhance

from PySide6.QtCore import Qt, QRectF, QStandardPaths
from PySide6.QtGui import QPixmap, QPainter, QColor, QIcon
from PySide6.QtSvg import QSvgRenderer
from PySide6.QtSvgWidgets import QSvgWidget
from PySide6.QtWidgets import (
    QApplication, QMainWindow, QWidget, QLabel,
    QPushButton, QFileDialog, QVBoxLayout, QHBoxLayout,
    QGroupBox, QMessageBox, QSlider, QCheckBox,
    QProgressBar, QSpinBox, QSplitter, QComboBox, QScrollArea,
    QDialog, QDialogButtonBox, QTabWidget, QTextBrowser
)


if os.environ.get("FLATPAK_ID") or getattr(sys, "frozen", False):
    pictures_folder = QStandardPaths.writableLocation(
        QStandardPaths.StandardLocation.PicturesLocation
    )
    OUTPUT_FOLDER = os.path.join(
        pictures_folder or os.path.expanduser("~/Pictures"),
        "ColorSVG"
    )
else:
    OUTPUT_FOLDER = os.path.expanduser("~/Projects/ColourSVG/output")


class PreviewWidget(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.pixmap = None
        self.renderer = None
        self.zoom = 1.0
        self.setMinimumSize(280, 300)
        self.setAttribute(Qt.WidgetAttribute.WA_OpaquePaintEvent)

    def set_image(self, path):
        self.pixmap = QPixmap(path)
        self.renderer = None
        self.zoom = 1.0
        self.update()

    def set_svg(self, path):
        renderer = QSvgRenderer(path)
        if not renderer.isValid():
            raise ValueError("The generated SVG could not be loaded.")
        self.renderer = renderer
        self.pixmap = None
        self.zoom = 1.0
        self.update()

    def clear(self):
        self.pixmap = None
        self.renderer = None
        self.update()

    def zoom_in(self):
        self.zoom = min(self.zoom * 1.25, 8.0)
        self.update()

    def zoom_out(self):
        self.zoom = max(self.zoom / 1.25, 0.1)
        self.update()

    def fit(self):
        self.zoom = 1.0
        self.update()

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)

        square = 16
        for y in range(0, self.height(), square):
            for x in range(0, self.width(), square):
                colour = QColor(
                    "#d0d0d0" if (x // square + y // square) % 2 == 0
                    else "#f0f0f0"
                )
                painter.fillRect(x, y, square, square, colour)

        if self.pixmap and not self.pixmap.isNull():
            width = self.pixmap.width()
            height = self.pixmap.height()
        elif self.renderer and self.renderer.isValid():
            size = self.renderer.defaultSize()
            width = size.width()
            height = size.height()
        else:
            painter.end()
            return

        if width <= 0 or height <= 0:
            painter.end()
            return

        scale = min(self.width() / width, self.height() / height) * self.zoom
        target_width = width * scale
        target_height = height * scale
        target = QRectF(
            (self.width() - target_width) / 2,
            (self.height() - target_height) / 2,
            target_width,
            target_height
        )

        painter.setRenderHint(QPainter.RenderHint.SmoothPixmapTransform)
        if self.pixmap and not self.pixmap.isNull():
            painter.drawPixmap(target, self.pixmap, QRectF(self.pixmap.rect()))
        elif self.renderer:
            self.renderer.render(painter, target)

        painter.end()


class ColourSVG(QMainWindow):
    def __init__(self):
        super().__init__()
        self.image_path = None
        self.svg_path = None

        self.setWindowTitle("ColorSVG")
        self.resize(1100, 700)
        self.setMinimumSize(900, 600)
        self.create_interface()
        self.create_help_menu()

    def create_help_menu(self):
        help_menu = self.menuBar().addMenu("&Help")

        about_action = help_menu.addAction("About ColorSVG")
        about_action.triggered.connect(self.show_about_dialog)

        credits_action = help_menu.addAction("Credits & Licences")
        credits_action.triggered.connect(self.show_about_dialog)

    def show_about_dialog(self):
        dialog = QDialog(self)
        dialog.setWindowTitle("About ColorSVG")
        dialog.resize(700, 560)

        layout = QVBoxLayout(dialog)
        tabs = QTabWidget()
        layout.addWidget(tabs)

        about_view = QTextBrowser()
        about_view.setOpenExternalLinks(True)
        about_view.setHtml("""
            <div style="font-family: sans-serif; padding: 10px;">
              <h1 style="margin-bottom: 2px;">ColorSVG</h1>
              <p style="color: #9fc8f2; font-size: 15px;">
                Image to SVG Converter
              </p>
              <p>Convert raster images into full-colour SVG vector artwork.</p>
              <hr>
              <p><b>Created by Mark Griffiths</b></p>
              <p>Contact:
                <a href="mailto:tuxmarkie@gmail.com">tuxmarkie@gmail.com</a>
              </p>
              <p>Copyright &copy; 2026 Mark Griffiths.</p>
              <p>ColorSVG is free software released under the
                <b>GNU General Public License, version 3 or later</b>.</p>
              <p><b>No warranty:</b> This program is distributed in the hope
                that it will be useful, but WITHOUT ANY WARRANTY; without even
                the implied warranty of MERCHANTABILITY or FITNESS FOR A
                PARTICULAR PURPOSE.</p>
              <p>Use the Credits &amp; Licences tab for acknowledgements and
                the Licence tab to read the full GPL text.</p>
              <p><a href="https://www.gnu.org/licenses/gpl-3.0.html">
                GNU GPL version 3</a></p>
            </div>
        """)
        tabs.addTab(about_view, "About")

        credits_view = QTextBrowser()
        credits_view.setOpenExternalLinks(True)
        credits_view.setHtml("""
            <div style="font-family: sans-serif; padding: 10px;">
              <h2>Credits &amp; acknowledgements</h2>
              <p>ColorSVG is made possible by these open-source projects:</p>
              <ul>
                <li><b>Python</b> — programming language
                  (<a href="https://www.python.org/">python.org</a>).
                  Python is distributed under the Python Software Foundation
                  License.</li>
                <li><b>PySide6 and Qt</b> — desktop user interface
                  (<a href="https://doc.qt.io/qtforpython/">Qt for Python</a>).
                  Qt for Python follows Qt's open-source licensing model;
                  see the Qt notices and licence terms for the components
                  included in a particular build.</li>
                <li><b>VTracer</b> — raster-to-vector conversion engine
                  (<a href="https://github.com/visioncortex/vtracer">
                  GitHub project</a>). The VTracer Python package metadata
                  identifies MIT OR Apache-2.0 licensing; the exact installed
                  release and its included notices must be checked for each
                  distribution.</li>
                <li><b>Pillow</b> — image processing
                  (<a href="https://python-pillow.org/">python-pillow.org</a>).
                  Pillow is distributed under the HPND licence.</li>
              </ul>
              <p>Third-party software remains the property of its respective
                copyright holders and is distributed under its own licence.</p>
              <p>See the THIRD-PARTY-LICENSES file supplied with ColorSVG for
                project links and distribution notes.</p>
            </div>
        """)
        tabs.addTab(credits_view, "Credits & Licences")

        license_view = QTextBrowser()
        license_path = os.path.join(
            os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
            "LICENSE"
        )
        try:
            with open(license_path, "r", encoding="utf-8") as license_file:
                license_view.setPlainText(license_file.read())
        except OSError:
            license_view.setPlainText(
                "The LICENSE file could not be found.\n\n"
                "ColorSVG is licensed under GNU GPL version 3 or later.\n"
                "https://www.gnu.org/licenses/gpl-3.0.html"
            )
        tabs.addTab(license_view, "GPL Licence")

        buttons = QDialogButtonBox(QDialogButtonBox.StandardButton.Close)
        buttons.rejected.connect(dialog.reject)
        buttons.accepted.connect(dialog.accept)
        layout.addWidget(buttons)

        dialog.exec()

    def add_adjustment(self, layout, title, slider_name, label_name,
                       minimum=0, maximum=200, default=100):
        group = QGroupBox(title)
        group_layout = QVBoxLayout(group)
        value_label = QLabel(f"{default}%")
        slider = QSlider(Qt.Orientation.Horizontal)
        slider.setRange(minimum, maximum)
        slider.setValue(default)
        slider.valueChanged.connect(
            lambda value, label=value_label: label.setText(f"{value}%")
        )
        group_layout.addWidget(value_label)
        group_layout.addWidget(slider)
        layout.addWidget(group)
        setattr(self, slider_name, slider)
        setattr(self, label_name, value_label)

    def create_interface(self):
        central = QWidget()
        self.setCentralWidget(central)
        main = QVBoxLayout(central)
        main.setContentsMargins(18, 18, 18, 18)
        main.setSpacing(12)

        header = QHBoxLayout()
        header.setSpacing(14)

        # The logo is an SVG asset, so it stays crisp at any display scale.
        self.logo_widget = QSvgWidget()
        logo_path = os.path.join(
            os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
            "assets", "colorsvg_logo.svg"
        )
        if os.path.exists(logo_path):
            self.logo_widget.load(logo_path)
            self.setWindowIcon(QIcon(logo_path))
            self.logo_widget.setFixedSize(66, 66)
            header.addWidget(self.logo_widget)

        title_area = QVBoxLayout()
        title = QLabel("ColorSVG")
        title.setStyleSheet(
            "font-size: 30px; font-weight: 800; color: #f4f7ff;"
        )
        subtitle = QLabel("Turn images into beautiful full-colour SVG vectors")
        subtitle.setStyleSheet("font-size: 12px; color: #aabbd2;")
        title_area.addWidget(title)
        title_area.addWidget(subtitle)
        header.addLayout(title_area)
        header.addStretch()
        self.status = QLabel("Ready")
        self.status.setStyleSheet("color: #80c6a0; font-weight: bold;")
        header.addWidget(self.status)
        main.addLayout(header)

        toolbar = QHBoxLayout()
        self.open_button = QPushButton("Open Image")
        self.open_button.clicked.connect(self.open_image)
        toolbar.addWidget(self.open_button)

        self.convert_button = QPushButton("Convert to SVG")
        self.convert_button.clicked.connect(self.convert_image)
        self.convert_button.setEnabled(False)
        toolbar.addWidget(self.convert_button)

        self.save_button = QPushButton("Save SVG As...")
        self.save_button.clicked.connect(self.save_svg)
        self.save_button.setEnabled(False)
        toolbar.addWidget(self.save_button)

        self.folder_button = QPushButton("Output Folder")
        self.folder_button.clicked.connect(self.open_output_folder)
        toolbar.addWidget(self.folder_button)
        toolbar.addStretch()
        main.addLayout(toolbar)

        splitter = QSplitter(Qt.Orientation.Horizontal)

        preview_panel = QWidget()
        preview_layout = QVBoxLayout(preview_panel)
        preview_layout.setContentsMargins(0, 0, 0, 0)

        preview_toolbar = QHBoxLayout()
        zoom_out_button = QPushButton("−")
        zoom_out_button.clicked.connect(self.zoom_out)
        preview_toolbar.addWidget(zoom_out_button)
        zoom_in_button = QPushButton("+")
        zoom_in_button.clicked.connect(self.zoom_in)
        preview_toolbar.addWidget(zoom_in_button)
        fit_button = QPushButton("Fit to Window")
        fit_button.clicked.connect(self.fit_previews)
        preview_toolbar.addWidget(fit_button)
        preview_toolbar.addStretch()
        preview_layout.addLayout(preview_toolbar)

        previews = QHBoxLayout()
        previews.setSpacing(12)

        original_group = QGroupBox("Original Image")
        original_layout = QVBoxLayout(original_group)
        self.original_preview = PreviewWidget()
        original_layout.addWidget(self.original_preview)

        svg_group = QGroupBox("Vector Preview")
        svg_layout = QVBoxLayout(svg_group)
        self.svg_preview = PreviewWidget()
        svg_layout.addWidget(self.svg_preview)

        previews.addWidget(original_group)
        previews.addWidget(svg_group)
        preview_layout.addLayout(previews, 1)
        splitter.addWidget(preview_panel)

        settings_panel = QWidget()
        settings_panel.setMinimumWidth(270)
        settings_panel.setMaximumWidth(360)
        settings = QVBoxLayout(settings_panel)

        settings_title = QLabel("Advanced Tracing Controls")
        settings_title.setStyleSheet("font-size: 18px; font-weight: bold;")
        settings.addWidget(settings_title)

        detail_group = QGroupBox("Image Detail / Resolution")
        detail_layout = QVBoxLayout(detail_group)
        self.detail_value = QLabel("100%")
        self.detail_slider = QSlider(Qt.Orientation.Horizontal)
        self.detail_slider.setRange(50, 150)
        self.detail_slider.setValue(100)
        self.detail_slider.valueChanged.connect(
            lambda value: self.detail_value.setText(f"{value}%")
        )
        detail_layout.addWidget(self.detail_value)
        detail_layout.addWidget(self.detail_slider)
        detail_help = QLabel(
            "Scales the image before tracing. Higher values can preserve "
            "smaller features but may create larger SVG files."
        )
        detail_help.setWordWrap(True)
        detail_help.setStyleSheet("color: #aab4c4;")
        detail_layout.addWidget(detail_help)
        settings.addWidget(detail_group)

        self.add_adjustment(settings, "Contrast", "contrast_slider",
                            "contrast_value")
        self.add_adjustment(settings, "Colour Saturation", "saturation_slider",
                            "saturation_value")
        self.add_adjustment(settings, "Sharpness", "sharpness_slider",
                            "sharpness_value")

        colour_group = QGroupBox("Colour Reduction")
        colour_layout = QVBoxLayout(colour_group)
        self.colour_check = QCheckBox("Limit number of colours")
        colour_layout.addWidget(self.colour_check)
        self.colour_spin = QSpinBox()
        self.colour_spin.setRange(8, 256)
        self.colour_spin.setValue(64)
        self.colour_spin.setSuffix(" colours")
        colour_layout.addWidget(self.colour_spin)
        colour_help = QLabel(
            "Fewer colours can simplify the vector artwork. More colours "
            "usually retain more subtle shading."
        )
        colour_help.setWordWrap(True)
        colour_help.setStyleSheet("color: #aab4c4;")
        colour_layout.addWidget(colour_help)
        settings.addWidget(colour_group)

        noise_group = QGroupBox("Noise Reduction")
        noise_layout = QVBoxLayout(noise_group)
        self.noise_check = QCheckBox("Apply median noise filter")
        noise_layout.addWidget(self.noise_check)
        self.noise_strength = QComboBox()
        self.noise_strength.addItems(["Light (3 × 3)", "Medium (5 × 5)"])
        noise_layout.addWidget(self.noise_strength)
        noise_help = QLabel(
            "Can remove tiny speckles, but stronger filtering may soften "
            "fine lines and small details."
        )
        noise_help.setWordWrap(True)
        noise_help.setStyleSheet("color: #aab4c4;")
        noise_layout.addWidget(noise_help)
        settings.addWidget(noise_group)

        edge_group = QGroupBox("Edge Enhancement")
        edge_layout = QVBoxLayout(edge_group)
        self.edge_check = QCheckBox("Enhance edges before tracing")
        edge_layout.addWidget(self.edge_check)
        edge_help = QLabel(
            "Applies a gentle sharpening filter to help define boundaries."
        )
        edge_help.setWordWrap(True)
        edge_help.setStyleSheet("color: #aab4c4;")
        edge_layout.addWidget(edge_help)
        settings.addWidget(edge_group)

        export_group = QGroupBox("Export")
        export_layout = QVBoxLayout(export_group)
        self.output_label = QLabel("Output: ColorSVG/output")
        self.output_label.setWordWrap(True)
        export_layout.addWidget(self.output_label)
        settings.addWidget(export_group)

        reset_button = QPushButton("Reset Adjustments")
        reset_button.clicked.connect(self.reset_adjustments)
        settings.addWidget(reset_button)
        settings.addStretch()

        # Put the settings panel inside a scroll area so every control
        # remains reachable when the application window is shorter.
        settings_scroll = QScrollArea()
        settings_scroll.setWidgetResizable(True)
        settings_scroll.setMinimumWidth(270)
        settings_scroll.setMaximumWidth(370)
        settings_scroll.setWidget(settings_panel)

        splitter.addWidget(settings_scroll)
        splitter.setStretchFactor(0, 1)
        splitter.setSizes([1050, 340])
        main.addWidget(splitter, 1)

        self.progress = QProgressBar()
        self.progress.setRange(0, 1)
        self.progress.setValue(0)
        self.progress.setTextVisible(False)
        main.addWidget(self.progress)

        self.setStyleSheet("""
            QMainWindow, QWidget {
                background-color: #182233;
                color: #edf3ff;
                font-size: 13px;
            }
            QLabel { color: #edf3ff; }
            QPushButton {
                background-color: #263b59;
                border: 1px solid #3e5b80;
                border-radius: 8px;
                padding: 10px 15px;
                color: #f4f7ff;
                font-weight: 600;
            }
            QPushButton:hover {
                background-color: #31547c;
                border-color: #5a9de3;
            }
            QPushButton:pressed { background-color: #1d6fba; }
            QPushButton:disabled {
                background-color: #252f40;
                color: #78869a;
                border-color: #354154;
            }
            QGroupBox {
                background-color: #202d42;
                border: 1px solid #3b506d;
                border-radius: 10px;
                margin-top: 13px;
                padding: 11px;
                font-weight: 700;
            }
            QGroupBox::title {
                subcontrol-origin: margin;
                left: 12px;
                padding: 0 6px;
                color: #dceaff;
            }
            QSlider::groove:horizontal {
                height: 6px;
                background: #34445d;
                border-radius: 3px;
            }
            QSlider::sub-page:horizontal {
                background: #2696ee;
                border-radius: 3px;
            }
            QSlider::handle:horizontal {
                background: #eaf5ff;
                border: 2px solid #2998f0;
                width: 15px;
                height: 15px;
                margin: -6px 0;
                border-radius: 8px;
            }
            QProgressBar {
                background: #111a29;
                border: 1px solid #354a67;
                border-radius: 5px;
                height: 8px;
            }
            QProgressBar::chunk {
                background: #2696ee;
                border-radius: 4px;
            }
            QSpinBox, QComboBox {
                background: #172337;
                border: 1px solid #405879;
                border-radius: 6px;
                padding: 6px;
                color: #f2f6ff;
            }
            QScrollArea {
                border: 1px solid #344963;
                border-radius: 9px;
                background: #202d42;
            }
            QCheckBox { spacing: 8px; }
            QCheckBox::indicator {
                width: 16px;
                height: 16px;
            }
        """)

    def reset_adjustments(self):
        self.detail_slider.setValue(100)
        self.contrast_slider.setValue(100)
        self.saturation_slider.setValue(100)
        self.sharpness_slider.setValue(100)
        self.colour_check.setChecked(False)
        self.colour_spin.setValue(64)
        self.noise_check.setChecked(False)
        self.noise_strength.setCurrentIndex(0)
        self.edge_check.setChecked(False)
        self.status.setText("Adjustments reset")

    def open_image(self):
        path, _ = QFileDialog.getOpenFileName(
            self,
            "Choose an image",
            os.path.expanduser("~/Pictures"),
            "Images (*.png *.jpg *.jpeg *.bmp *.webp *.tif *.tiff)"
        )
        if not path:
            return

        pixmap = QPixmap(path)
        if pixmap.isNull():
            QMessageBox.warning(self, "Image Error",
                                "Could not open this image.")
            return

        self.image_path = path
        self.svg_path = None
        self.original_preview.set_image(path)
        self.svg_preview.clear()
        self.convert_button.setEnabled(True)
        self.save_button.setEnabled(False)
        self.status.setText("Image loaded")

    def convert_image(self):
        if not self.image_path:
            return

        self.open_button.setEnabled(False)
        self.convert_button.setEnabled(False)
        self.save_button.setEnabled(False)
        self.progress.setRange(0, 0)
        self.status.setText("Preparing image...")
        QApplication.processEvents()

        temp_path = None
        try:
            os.makedirs(OUTPUT_FOLDER, exist_ok=True)
            filename = os.path.splitext(os.path.basename(self.image_path))[0]
            output_path = os.path.join(OUTPUT_FOLDER, filename + ".svg")

            with Image.open(self.image_path) as source:
                image = source.convert("RGB")

            # Apply tonal and colour adjustments. 100% means unchanged.
            image = ImageEnhance.Contrast(image).enhance(
                self.contrast_slider.value() / 100.0
            )
            image = ImageEnhance.Color(image).enhance(
                self.saturation_slider.value() / 100.0
            )
            image = ImageEnhance.Sharpness(image).enhance(
                self.sharpness_slider.value() / 100.0
            )

            if self.noise_check.isChecked():
                filter_size = 3 if self.noise_strength.currentIndex() == 0 else 5
                image = image.filter(ImageFilter.MedianFilter(size=filter_size))

            if self.edge_check.isChecked():
                image = image.filter(
                    ImageFilter.UnsharpMask(radius=2, percent=125, threshold=3)
                )

            detail = self.detail_slider.value() / 100.0
            if detail != 1.0:
                new_size = (
                    max(1, int(image.width * detail)),
                    max(1, int(image.height * detail))
                )
                image = image.resize(new_size, Image.Resampling.LANCZOS)

            if self.colour_check.isChecked():
                image = image.quantize(
                    colors=self.colour_spin.value(),
                    method=Image.Quantize.MEDIANCUT
                ).convert("RGB")

            with tempfile.NamedTemporaryFile(suffix=".png", delete=False) as temp_file:
                temp_path = temp_file.name
            image.save(temp_path, format="PNG")

            self.status.setText("Tracing vector artwork...")
            QApplication.processEvents()

            # Keep the tested VTracer defaults; do not pass extra options here.
            vtracer.convert_image_to_svg_py(temp_path, output_path)

            self.svg_preview.set_svg(output_path)
            self.svg_path = output_path
            self.save_button.setEnabled(True)
            self.status.setText("Conversion successful")
            self.output_label.setText("Saved in: " + OUTPUT_FOLDER)

        except Exception as error:
            self.svg_path = None
            QMessageBox.critical(self, "Conversion Error", str(error))
            self.status.setText("Conversion failed")

        finally:
            if temp_path and os.path.exists(temp_path):
                os.remove(temp_path)
            self.progress.setRange(0, 1)
            self.progress.setValue(1)
            self.open_button.setEnabled(True)
            self.convert_button.setEnabled(self.image_path is not None)

    def zoom_in(self):
        self.original_preview.zoom_in()
        self.svg_preview.zoom_in()

    def zoom_out(self):
        self.original_preview.zoom_out()
        self.svg_preview.zoom_out()

    def fit_previews(self):
        self.original_preview.fit()
        self.svg_preview.fit()

    def save_svg(self):
        if not self.svg_path or not os.path.exists(self.svg_path):
            return

        filename = os.path.basename(self.svg_path)
        destination, _ = QFileDialog.getSaveFileName(
            self,
            "Save SVG",
            os.path.join(OUTPUT_FOLDER, filename),
            "SVG Files (*.svg)"
        )
        if not destination:
            return
        if not destination.lower().endswith(".svg"):
            destination += ".svg"

        try:
            shutil.copy2(self.svg_path, destination)
            self.status.setText("SVG exported successfully")
            QMessageBox.information(
                self,
                "Export Complete",
                "Your SVG has been saved to:\n" + destination
            )
        except Exception as error:
            QMessageBox.critical(self, "Export Error", str(error))

    def open_output_folder(self):
        os.makedirs(OUTPUT_FOLDER, exist_ok=True)
        os.spawnlp(os.P_NOWAIT, "xdg-open", "xdg-open", OUTPUT_FOLDER)


if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = ColourSVG()
    window.show()
    sys.exit(app.exec())
