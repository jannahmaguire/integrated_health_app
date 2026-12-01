"""Image Recognition: Hansen Durand."""

import argparse

import numpy as np
from PIL import Image


def HSV_formula(red_RGB, green_RGB, blue_RGB):
    """Convert RGB intensities into hue, saturation, and value."""
    r, g, b = red_RGB / 255, green_RGB / 255, blue_RGB / 255
    value = max(r, g, b)
    difference = value - min(r, g, b)
    saturation = difference / value if value else 0

    if not difference:
        hue = 0
    elif value == r:
        hue = 60 * (((g - b) / difference) % 6)
    elif value == g:
        hue = 60 * ((b - r) / difference + 2)
    else:
        hue = 60 * ((r - g) / difference + 4)

    return hue, saturation, value


def classify_pixel(red_RGB, green_RGB, blue_RGB):
    """Classify a pixel by its hue, saturation, and brightness."""
    h, s, v = HSV_formula(red_RGB, green_RGB, blue_RGB)

    if v <= 0.15:
        return "Black"
    if s <= 0.15:
        return "White" if v >= 0.85 else "Gray"
    if s >= 0.30 and v <= 0.65 and 10 <= h <= 40:
        return "Brown"
    if s <= 0.65 and v > 0.70 and (h >= 315 or h <= 15):
        return "Pink"
    if s >= 0.30 and (h >= 345 or h < 15):
        return "Red"
    if s >= 0.30 and v > 0.65 and 15 <= h <= 40:
        return "Orange"
    if s >= 0.25 and v > 0.40 and 40 < h <= 70:
        return "Yellow"
    if s >= 0.20 and 70 < h <= 165:
        return "Green"
    if s >= 0.20 and 165 < h <= 255:
        return "Blue"
    if s >= 0.20 and 255 < h < 345:
        return "Purple"

    return "Gray"


# Map the colors in the original photo to dinner foods.
DINNER_COLORS = {
    "Brown": "Steak",
    "Pink": "Steak",
    "White": "Rice",
    "Green": "Broccoli",
}

# Choose what color to draw for each food in the highlighted image.
HIGHLIGHT_COLORS = {
    "Steak": (194, 126, 121),
    "Rice": (80, 160, 255),
    "Broccoli": (0, 255, 0),
    "Plate/Background": (128, 128, 128),
}


def analyze_foods(red, green, blue):
    """Count dinner food pixels and return a highlighted image."""
    counts = {"Steak": 0, "Rice": 0, "Broccoli": 0, "Plate/Background": 0}
    height, width = red.shape
    highlighted = np.zeros((height, width, 3), dtype=np.uint8)

    # Use the same food label for counting and highlighting each pixel.
    for row in range(height):
        for col in range(width):
            color = classify_pixel(red[row, col], green[row, col], blue[row, col])
            food = DINNER_COLORS.get(color, "Plate/Background")
            counts[food] += 1
            highlighted[row, col] = HIGHLIGHT_COLORS[food]

    return counts, Image.fromarray(highlighted)


def identify_foods(red, green, blue):
    """Return the pixel counts for the dinner plate."""
    counts, _ = analyze_foods(red, green, blue)
    return counts


def covert_img(red, green, blue):
    """Return the highlighted image for the dinner plate."""
    _, highlighted = analyze_foods(red, green, blue)
    return highlighted


def main():
    """Run the image recognition demo on a local photo."""
    parser = argparse.ArgumentParser()
    parser.add_argument("photo", nargs="?", default="SteakDinner.jpeg")
    args = parser.parse_args()

    try:
        with Image.open(args.photo) as photo:
            original = photo.convert("RGB")
    except OSError:
        print(f"Could not open {args.photo}.")
        return

    pixels = np.array(original)
    red, green, blue = pixels[:, :, 0], pixels[:, :, 1], pixels[:, :, 2]
    counts, highlighted = analyze_foods(red, green, blue)

    for food, count in counts.items():
        if count:
            print(f"{food} covers {count / red.size:.2%} of the image.")

    original.show()
    highlighted.show()


if __name__ == "__main__":
    main()