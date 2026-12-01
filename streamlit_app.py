"""Jannah, Annabelle, Omar, and Hansen - Health App."""

import numpy as np
import streamlit as st
from PIL import Image

from calories import estimate_calories
from food_id import analyze_foods


# Match each food label to its USDA lookup name and starting cooked weight.
DINNER_FOODS = {
    "Steak": ("steak", 230),
    "Rice": ("white rice", 150),
    "Broccoli": ("cooked broccoli", 100),
}


def show_meal_tab():
    """Show the uploaded dinner photo, highlight foods, and estimate calories."""
    photo_file = st.file_uploader(
        "Upload a dinner photo",
        type=["webp", "png", "jpg", "jpeg"],
    )

    if photo_file is None:
        st.info("Upload a photo of your steak, white rice, and broccoli.")
        return

    try:
        with Image.open(photo_file) as photo:
            original = photo.convert("RGB")
    except (OSError, Image.DecompressionBombError):
        st.error("Could not open the photo. Try uploading a different image.")
        return

    st.image(original, caption="Original dinner photo")

    # Analyze a smaller copy to speed up the pixel-by-pixel color checks.
    preview = original.copy()
    preview.thumbnail((600, 600))
    pixels = np.array(preview)

    red = pixels[:, :, 0]
    green = pixels[:, :, 1]
    blue = pixels[:, :, 2]
    counts, highlighted = analyze_foods(red, green, blue)

    st.image(
        highlighted,
        caption="Pink-brown = steak, white = rice, green = broccoli",
    )
    st.write(f"Plate and background: {counts['Plate/Background'] / red.size:.2%}")

    # Ignore small patches of color that can come from glare or shadows.
    detected_foods = []
    for food in DINNER_FOODS:
        if counts.get(food, 0) / red.size >= 0.01:
            detected_foods.append(food)

    if not detected_foods:
        st.warning("No known dinner foods were detected in the photo.")
        return

    # Wait for the portion weights before making any USDA requests.
    with st.form("dinner_portions"):
        meal = []

        for food in detected_foods:
            lookup_name, starting_grams = DINNER_FOODS[food]
            grams = st.number_input(
                f"{food} cooked portion (g)",
                min_value=1,
                value=starting_grams,
            )
            meal.append((food, lookup_name, grams))

        calculate = st.form_submit_button("Calculate calories")

    if not calculate:
        return

    total = 0.0
    counted = 0

    for food, lookup_name, grams in meal:
        try:
            calories, source = estimate_calories(lookup_name, grams)
        except RuntimeError as error:
            st.warning(str(error))
            continue

        if calories is None:
            st.warning(f"No usable USDA calorie value for {food}.")
            continue

        st.write(f"{food} ({grams} g): **{calories:.1f} kcal** · {source}")
        total += calories
        counted += 1

    if counted == 0:
        st.error("No calorie estimates could be calculated.")
    else:
        label = "Estimated meal total" if counted == len(meal) else "Partial total"
        st.metric(label, f"{total:.1f} kcal")


def main():
    """Display the Meal tab."""
    st.title("Team Health App")
    (meal_tab,) = st.tabs(["Meal"])

    with meal_tab:
        show_meal_tab()


if __name__ == "__main__":
    main()