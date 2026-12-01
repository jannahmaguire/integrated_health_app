"""Calorie Lookup: Annabelle Marsh."""

import math
import os

import requests


USDA_FOOD_IDS = {
    "steak": 168634,            # Lean, broiled top sirloin
    "white rice": 168878,       # Cooked long-grain white rice
    "cooked broccoli": 169967,  # Boiled and drained broccoli
}

# Saved USDA reference values in kcal per 100 g for the same foods.
USDA_REFERENCE_KCAL = {
    "steak": 183,
    "white rice": 130,
    "cooked broccoli": 35,
}


class USDALookupError(RuntimeError):
    """Keep the HTTP status so the app can recognize a rate limit."""

    def __init__(self, message, status=None):
        """Store the message and HTTP status."""
        super().__init__(message)
        self.status = status


def portion_calories(grams, calories_per_100):
    """Scale calories per 100 g to the edible portion weight."""
    return grams / 100 * calories_per_100


def calories_for_food(food_name, grams):
    """Fetch the live USDA calorie estimate for one portion.

    food_name is the USDA lookup name and grams is the edible portion weight.
    Return calories in kcal, or None if no usable energy value is available.
    Raise RuntimeError if the request or response fails.
    """
    label = food_name.strip().lower()
    food_id = USDA_FOOD_IDS.get(label)
    if food_id is None:
        return None

    # Keep the key in the environment so it stays out of the source code.
    key = os.getenv("USDA_API_KEY", "").strip() or "DEMO_KEY"
    url = f"https://api.nal.usda.gov/fdc/v1/food/{food_id}"

    try:
        response = requests.get(url, params={"api_key": key}, timeout=15)
        response.raise_for_status()
    except requests.RequestException as error:
        # Report the status without including the URL, which contains the key.
        status = error.response.status_code if error.response is not None else None
        detail = f"HTTP {status}" if status is not None else type(error).__name__
        raise USDALookupError(
            f"USDA request failed for {food_name} ({detail}).", status
        ) from None

    try:
        food_data = response.json()
    except ValueError:
        raise RuntimeError(f"USDA returned unreadable data for {food_name}.") from None

    nutrients = food_data.get("foodNutrients") if isinstance(food_data, dict) else None
    if not isinstance(nutrients, list):
        raise RuntimeError(f"USDA returned no usable nutrient list for {food_name}.")

    for entry in nutrients:
        if not isinstance(entry, dict):
            continue

        nutrient = entry.get("nutrient")
        if not isinstance(nutrient, dict):
            continue

        # Nutrient 1008 is energy in kilocalories.
        unit = str(nutrient.get("unitName", "")).upper()
        if nutrient.get("id") == 1008 and unit == "KCAL":
            amount = entry.get("amount")
            if type(amount) in (int, float) and math.isfinite(amount) and amount >= 0:
                return portion_calories(grams, amount)

    return None


def estimate_calories(food_name, grams):
    """Return an estimate and its source, with a saved backup for HTTP 429."""
    try:
        return calories_for_food(food_name, grams), "Live USDA lookup"
    except USDALookupError as error:
        reference = USDA_REFERENCE_KCAL.get(food_name.strip().lower())
        if error.status == 429 and reference is not None:
            return portion_calories(grams, reference), "Saved USDA reference (rate limit)"
        raise


def total_calories(meal):
    """Print estimates for a list of (food name, grams) pairs and return their sum."""
    total = 0.0
    counted = 0

    for food, grams in meal:
        try:
            calories, source = estimate_calories(food, grams)
        except RuntimeError as error:
            print(f"Warning: {error}")
            continue

        if calories is None:
            print(f"Warning: No usable USDA calorie value for {food}.")
            continue

        total += calories
        counted += 1
        print(f"{food} ({grams:g} g): {calories:.1f} kcal [{source}]")

    if counted == 0:
        print("No calorie estimates could be calculated.")
    else:
        label = "Estimated meal total" if counted == len(meal) else "Partial total"
        print(f"{label}: {total:.1f} kcal")

    return total


def main():
    """Run the calorie lookup independently using the sample dinner weights."""
    meal = [("steak", 230), ("white rice", 150), ("cooked broccoli", 100)]
    total_calories(meal)


if __name__ == "__main__":
    main()