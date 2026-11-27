# ColorSVG

**ColorSVG** is a free, open-source desktop application for converting raster
images into full-colour SVG vector artwork.

- **Created by:** Mark Griffiths
- **Contact:** tuxmarkie@gmail.com
- **Copyright:** Copyright (C) 2026 Mark Griffiths
- **Licence:** GNU General Public License, version 3 or (at your option) any
  later version (`GPL-3.0-or-later`)

## Features

- Open PNG, JPEG, BMP, WebP and TIFF images.
- Convert images to SVG using VTracer.
- Preview the original image and generated SVG side by side.
- Adjust detail/resolution, contrast, saturation and sharpness.
- Optional colour reduction, median noise reduction and edge enhancement.
- Zoom previews and fit them to the preview area.
- Save the generated SVG to a chosen location.

## Requirements

- Python 3
- PySide6
- Pillow
- VTracer (`vtracer` Python package)

Install the Python dependencies in a virtual environment:

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

Run ColorSVG:

```bash
python app/main.py
```

The application creates its default output folder at
`~/Projects/ColourSVG/output`.

## Licence and source

ColorSVG is free software. You may use, study, modify and redistribute it under
the terms of the GNU GPL version 3 or any later version published by the Free
Software Foundation. See the `LICENSE` file for the complete licence text.

This licence applies to ColorSVG's own code and assets to the extent that
Mark Griffiths holds the relevant rights. Third-party components remain under
their respective licences; see `THIRD-PARTY-LICENSES`.

## Contact

For questions, bug reports and suggestions:

**tuxmarkie@gmail.com**


## Flatpak packaging

See `flatpak/README-BUILD.md` for instructions to build and install the KDE Flatpak locally.
