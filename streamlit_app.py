import streamlit as st
"""Jannah, Annabelle, Omar, and Hansen - Health App"""


import numpy as np
import streamlit as st
from PIL import Image

from calories import calories_for_food
from food_id import identify_foods
from food_id import covert_img, identify_dinner, identify_foods

from pulse import calculate_bpm
from pulse import find_peaks 

def show_pulse_tab():
    """Calculate the average pulse rate from collected data"""
    pulse_file = st.file_uploader(
        "Upload a file of pulse data", type=['csv']
    )
    if pulse_file is None:
        st.info("Upload raw signal data to get started.")
        return

    
    try:
        times = []
        pulse_readings = []
        lines = pulse_file.getvalue().decode("utf-8").splitlines()
        for line in lines[1:]:
            stripped = line.strip()
            if not stripped:
                continue
            line_split = stripped.split(",")
            if len(line_split) >= 2:
                times.append(float(line_split[0]))
                pulse_readings.append(float(line_split[1]))

        peaks = find_peaks(times.copy(), pulse_readings.copy())
        bpm = calculate_bpm(peaks)
        st.metric("Average BPM", f"{bpm:.1f}")

    except Exception as e:
        st.error(f"Could not process file: {e}")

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

    (pulse_tab,) = st.tabs(["Pulse Sensing"])

    with pulse_tab:
        show_pulse_tab()





if __name__ == "__main__":
    main()
