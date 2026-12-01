"""Jannah, Annabelle, Omar, and Hansen - Health App"""
from food_id import covert_img, identify_foods
import numpy as np
import streamlit as st
from PIL import Image

from calories import calories_for_food
from food_id import identify_foods


def show_meal_tab():
    """Display the meal photo and calculate calories for detected foods."""
    photo_file = st.file_uploader(
        "Upload a meal photo", type=["png", "jpg", "jpeg", "webp"]
    )
    if photo_file is None:
        st.info("Upload a photo to get started.")
        return

    try:
        with Image.open(photo_file) as photo:
            pixels = np.array(photo.convert("RGB"))
    except OSError:
        st.error("This photo could not be opened. Try another image.")
        return

    st.image(pixels, caption="Original meal photo")

    # Separate the photo into its red, green, and blue channels.
    red = pixels[:, :, 0]
    green = pixels[:, :, 1]
    blue = pixels[:, :, 2]
    food_counts = identify_foods(red, green, blue)
    highlighted_photo = covert_img(red, green, blue)
    st.image(highlighted_photo, caption="Detected foods: red = apple, yellow = banana, green = broccoli")

    # Start with the sample plate estimates and let the user change them.
    portion_estimates = {"Apple": 150, "Banana": 120, "Broccoli": 100}
    detected_foods = []
    for food, grams in portion_estimates.items():
        if food_counts.get(food, 0) > 0:
            detected_foods.append((food, grams))

    if not detected_foods:
        st.warning("No known foods were detected in the photo.")
        return

    # Wait until the user clicks Calculate before making USDA requests.
    with st.form("meal_portions"):
        meal = []
        for food, default_grams in detected_foods:
            grams = st.number_input(
                f"{food} portion (g)", min_value=1, value=default_grams
            )
            meal.append((food, grams))
        calculate = st.form_submit_button("Calculate calories")

    if not calculate:
        return

    total = 0.0
    counted = 0
    for food, grams in meal:
        try:
            calories = calories_for_food(food, grams)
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