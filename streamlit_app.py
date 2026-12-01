"""Jannah, Annabelle, Omar, and Hansen - Health App."""

import numpy as np
import streamlit as st
from PIL import Image

from calories import calories_for_food
from food_id import analyze_foods


def show_meal_tab():
    """Display the dinner photo, highlighted foods, and estimated calories."""
    photo_file = st.file_uploader(
        "Upload a dinner photo", type=["png", "jpg", "jpeg", "webp"]
    )
    if photo_file is None:
        st.info("Upload a photo of your steak, rice, and broccoli to get started.")
        return

    try:
        with Image.open(photo_file) as photo:
            original = photo.convert("RGB")
    except (OSError, Image.DecompressionBombError):
        st.error("This photo could not be opened. Try another image.")
        return

    st.image(original, caption="Original meal photo")

    # Analyze a smaller copy to speed up the pixel-by-pixel color checks.
    preview = original.copy()
    preview.thumbnail((600, 600))
    pixels = np.array(preview)
    red, green, blue = pixels[:, :, 0], pixels[:, :, 1], pixels[:, :, 2]

    food_counts, highlighted = analyze_foods(red, green, blue)
    st.image(
        highlighted,
        caption="Pink-brown = steak, blue = rice, green = broccoli",
    )

    # Pair each image label with its USDA lookup name and default cooked weight.
    dinner_foods = {
        "Steak": ("steak", 230),
        "Rice": ("white rice", 150),
        "Broccoli": ("cooked broccoli", 100),
    }

    # Ignore tiny patches of color that can come from glare or shadows.
    minimum_pixels = max(1, red.size // 100)
    detected = [
        food for food in dinner_foods if food_counts.get(food, 0) >= minimum_pixels
    ]
    if not detected:
        st.warning("No known foods were detected in the photo.")
        return

    # Make the USDA requests after the user submits the portion weights.
    with st.form("meal_portions"):
        meal = []
        for food in detected:
            lookup_name, default_grams = dinner_foods[food]
            grams = st.number_input(
                f"{food} portion (g)", min_value=1, value=default_grams
            )
            meal.append((food, lookup_name, grams))

        calculate = st.form_submit_button("Calculate calories")

    if not calculate:
        return

    total = 0.0
    counted = 0

    for food, lookup_name, grams in meal:
        try:
            calories = calories_for_food(lookup_name, grams)
        except RuntimeError as error:
            st.warning(str(error))
            continue

        if calories is None:
            st.warning(f"No USDA calorie value was available for {food}.")
            continue

        st.write(f"{food} ({grams} g): {calories:.1f} kcal")
        total += calories
        counted += 1

    if counted == 0:
        st.error("No calorie estimates could be calculated.")
    else:
        label = "Meal total" if counted == len(meal) else "Partial total"
        st.metric(label, f"{total:.1f} kcal")


def main():
    """Create the Meal tab and display its contents."""
    st.title("Team Health App")
    (meal_tab,) = st.tabs(["Meal"])

    with meal_tab:
        show_meal_tab()


if __name__ == "__main__":
    main()