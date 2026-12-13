"""Jannah, Annabelle, Omar, and Hansen - Health App."""
import tempfile
import numpy as np
import streamlit as st
from PIL import Image

from calories import calories_for_food, estimate_calories
from food_id import identify_foods
from food_id import covert_img, identify_foods, analyze_foods
from gps import load_route, total_distance, calculate_average_speed, plot_route

from pulse import calculate_bpm, plot_data
from pulse import find_peaks


# Match each food label to its USDA lookup name and starting cooked weight.
DINNER_FOODS = {
    "Steak": ("steak", 230),
    "Rice": ("white rice", 150),
    "Broccoli": ("cooked broccoli", 100),
}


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

        peak_plot = plot_data(times, pulse_readings)
        st.pyplot(peak_plot)

    except Exception as e:
        st.error(f"Could not process file: {e}")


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

    # Display each food's percentage of the entire image.
    for food in DINNER_FOODS:
        st.write(f"{food}: {counts.get(food, 0) / red.size:.2%}")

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


def show_gps_tab():
    """Upload GPS data and calculate the distance, elapsed time, and average speed."""

    gps_file = st.file_uploader(
        "Upload a file of GPS route data",
        type=["txt"],
        key="gps_file")

    if gps_file is None:
        st.info("Upload your Arduino GPS recording to get started.")
        return

    try:
        # Save the uploaded GPS data temporarily so load_route can read it.
        with tempfile.NamedTemporaryFile(
            mode="wb", suffix=".txt", delete=False
        ) as temp_file:
            temp_file.write(gps_file.getvalue())
            temp_filename = temp_file.name

        try:
            # Load the GPS readings.
            route = load_route(temp_filename)
        finally:
            import os
            os.remove(temp_filename)

        # Calculate the total distance.
        distance = total_distance(route)

        # Calculate the total elapsed time.
        time_elapsed = route[-1][2] - route[0][2]

        # Calculate the average speed.
        average_speed = calculate_average_speed(
            distance, time_elapsed
        )

        # Display the GPS results.
        st.subheader("GPS Route Results")

        col1, col2, col3 = st.columns(3)

        col1.metric("Total Distance", f"{distance:.2f} m")
        col2.metric("Elapsed Time", f"{time_elapsed:.2f} s")
        col3.metric("Average Speed", f"{average_speed:.2f} m/s")

        # Display the GPS route graph.
        st.subheader("Walking Route")

        figure = plot_route(route)
        st.pyplot(figure)

        import matplotlib.pyplot as plt
        plt.close(figure)

    except (ValueError, OSError, UnicodeDecodeError) as error:
        st.error(f"Could not process GPS file: {error}")


def main():
    """Display the Meal tab."""
    st.title("Integrated Health App")
    (meal_tab,) = st.tabs(["Meal"])

    with meal_tab:
        show_meal_tab()

    (pulse_tab,) = st.tabs(["Pulse Sensing"])

    with pulse_tab:
        show_pulse_tab()

    (gps_tab,) = st.tabs(["GPS Route"])
    with gps_tab:
        show_gps_tab()


if __name__ == "__main__":
    main()