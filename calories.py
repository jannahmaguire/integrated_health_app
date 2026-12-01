"""Calorie Lookup: Annabelle Marsh."""

import math
import os

import requests


# Match each food to its USDA record for the cooked version.
USDA_FOOD_IDS = {
    "steak": 168634,            # Lean, broiled top sirloin
    "white rice": 168878,       # Cooked long-grain white rice
    "cooked broccoli": 169967,  # Boiled and drained broccoli
}


def portion_calories(grams, calories_per_100):
    """Calculate calories for an edible portion."""
    return grams / 100 * calories_per_100


def calories_for_food(food_name, grams):
    """Return a portion's calories, or None if USDA has no usable value."""
    food_id = USDA_FOOD_IDS.get(food_name.strip().lower())
    if food_id is None:
        return None

    key = os.getenv("USDA_API_KEY") or "DEMO_KEY"
    url = f"https://api.nal.usda.gov/fdc/v1/food/{food_id}"

    try:
        response = requests.get(url, params={"api_key": key}, timeout=15)
        response.raise_for_status()
    except requests.RequestException as error:
        detail = type(error).__name__
        if error.response is not None:
            detail = f"HTTP {error.response.status_code}"
        raise RuntimeError(
            f"USDA request failed for {food_name} ({detail})."
        ) from None

    try:
        food_data = response.json()
    except ValueError:
        raise RuntimeError(
            f"USDA returned unreadable data for {food_name}."
        ) from None

    nutrients = food_data.get("foodNutrients") if isinstance(food_data, dict) else None
    if not isinstance(nutrients, list):
        raise RuntimeError(f"USDA returned no usable nutrient list for {food_name}.")

    for entry in nutrients:
        if not isinstance(entry, dict):
            continue

        nutrient = entry.get("nutrient")
        if not isinstance(nutrient, dict):
            continue

        # USDA nutrient 1008 is energy in kilocalories.
        unit = str(nutrient.get("unitName", "")).upper()
        if nutrient.get("id") == 1008 and unit == "KCAL":
            amount = entry.get("amount")
            if type(amount) in (int, float) and math.isfinite(amount) and amount >= 0:
                return portion_calories(grams, amount)

    return None


def total_calories(meal):
    """Print each portion's calories and return the sum of successful lookups."""
    total = 0.0
    complete = True

    for food, grams in meal:
        try:
            calories = calories_for_food(food, grams)
        except RuntimeError as error:
            print(f"Warning: {error}")
            complete = False
            continue

        if calories is None:
            print(f"Warning: No USDA calorie value for {food}.")
            complete = False
            continue

        total += calories
        print(f"{food} ({grams:g} g): {calories:.1f} kcal")

    label = "Total calories" if complete else "Partial total"
    print(f"{label}: {total:.1f} kcal")
    return total


def main():
    """Run the calorie lookup on the sample steak dinner."""
    meal = [("steak", 230), ("white rice", 150), ("cooked broccoli", 100)]
    total_calories(meal)


if __name__ == "__main__":
    main()