
import vtracer
import os

image = input("Enter full path to your image: ")

if not os.path.isfile(image):
    print("Image file not found!")
    raise SystemExit(1)

print("Starting VTracer...")

vtracer.convert_image_to_svg_py(
    image,
    "/tmp/colour-test.svg",
    colormode="color",
    hierarchical="stacked",
    mode="spline",
    filter_speckle=4,
    color_precision=6,
    layer_difference=16,
    corner_threshold=60,
    length_threshold=4.0,
    max_iterations=10,
    splice_threshold=45,
    path_precision=5
)

print("CONVERSION SUCCESSFUL!")
print("SVG size:", os.path.getsize("/tmp/colour-test.svg"), "bytes")
