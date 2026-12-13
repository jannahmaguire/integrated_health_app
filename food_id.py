"""Image Recognition: Hansen Durand."""

from pathlib import Path

import numpy as np
from PIL import Image


# Find the uploaded photo in the same folder as this file.
DINNER_PHOTO = Path(__file__).with_name("Steak_White_Rice_and_Broccoli(1).webp")

DINNER_COLORS = {
    "Brown": "Steak",
    "Pink": "Steak",
    "White": "Rice",
    "Green": "Broccoli",
}

HIGHLIGHT_COLORS = {
    "Steak": (194, 126, 121),
    "Rice": (255, 255, 255),
    "Broccoli": (0, 255, 0),
    "Plate/Background": (128, 128, 128),
}


def HSV_formula(red_RGB, green_RGB, blue_RGB):
    """Convert one pixel from RGB to hue, saturation, and brightness."""
    # Scale the RGB channels from 0–255 to 0–1.
    r = red_RGB / 255
    g = green_RGB / 255
    b = blue_RGB / 255

    value = max(r, g, b)
    difference = value - min(r, g, b)
    saturation = difference / value if value else 0

    # The strongest channel determines which hue formula to use.
    if difference == 0:
        hue = 0
    elif value == r:
        hue = 60 * (((g - b) / difference) % 6)
    elif value == g:
        hue = 60 * ((b - r) / difference + 2)
    else:
        hue = 60 * ((r - g) / difference + 4)

    return hue, saturation, value


def classify_pixel(red_RGB, green_RGB, blue_RGB):
    """Return a color category for one pixel."""
    h, s, v = HSV_formula(red_RGB, green_RGB, blue_RGB)

    # Check dark and nearly colorless pixels before the hue ranges.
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


def analyze_foods(red, green, blue):
    """Count the pixels assigned to each food and draw the highlighted image.

    red, green, and blue are matching 2D arrays from the photo.
    Return a dictionary of pixel counts and a highlighted Pillow image.
    """
    counts = dict.fromkeys(HIGHLIGHT_COLORS, 0)
    height, width = red.shape

    # Draw into a fresh array so the original picture stays intact.
    highlighted = np.zeros((height, width, 3), dtype=np.uint8)

    for row in range(height):
        for col in range(width):
            color = classify_pixel(red[row, col], green[row, col], blue[row, col])
            food = DINNER_COLORS.get(color, "Plate/Background")
            counts[food] += 1
            highlighted[row, col] = HIGHLIGHT_COLORS[food]

    return counts, Image.fromarray(highlighted)


def identify_foods(red, green, blue):
    """Return the food pixel counts."""
    counts, _ = analyze_foods(red, green, blue)
    return counts


def covert_img(red, green, blue):
    """Return the highlighted food image."""
    _, highlighted = analyze_foods(red, green, blue)
    return highlighted


def main():
    """Open the example dinner and show both images."""
    try:
        with Image.open(DINNER_PHOTO) as photo:
            original = photo.convert("RGB")
    except (OSError, Image.DecompressionBombError):
        print(f"Could not open {DINNER_PHOTO.name}. Check the filename and folder.")
        return

    pixels = np.array(original)
    red = pixels[:, :, 0]
    green = pixels[:, :, 1]
    blue = pixels[:, :, 2]
    counts, highlighted = analyze_foods(red, green, blue)

    total_pixels = sum(counts.values())

    for food in ("Steak", "Rice", "Broccoli", "Plate/Background"):
        percentage = counts[food] / total_pixels * 100
        st.write(f"{food}: {percentage:.2f}% of the image")

    original.show()
    highlighted.show()


if __name__ == "__main__":
    main()