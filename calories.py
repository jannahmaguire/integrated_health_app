"""Calorie Lookup: Annabelle Marsh"""

import math
import os

import requests


# Match each food name to its USDA FoodData Central record.
USDA_FOOD_IDS = {
    "apple": 171688,     # Raw apple with skin
    "banana": 173944,    # Raw banana
    "broccoli": 170379,  # Raw broccoli
    "steak": 168634,            # Cooked top sirloin, lean only
    "white rice": 168878,       # Cooked long-grain white rice
    "cooked broccoli": 169967,  # Boiled and drained broccoli
}


def portion_calories(grams, calories_per_100):
    """Calculate the calories in a portion of a given weight."""
    # Divide by 100 to find how many 100 g portions we have.
    return grams / 100 * calories_per_100


def calories_for_food(food_name, grams):
    """Look up a food's USDA energy value and scale it to the portion.

    food_name is the food label, and grams is the edible portion's weight.
    Return the portion's calories, or None if no usable value is available.
    Raise RuntimeError if the request fails or the response is malformed.
    """
    # Accept labels like "Apple" and " apple " as well as "apple".
    label = food_name.strip().lower()
    fdc_id = USDA_FOOD_IDS.get(label)
    if fdc_id is None:
        return None

    # Read the key from the environment. Use the demo key for quick tests.
    api_key = os.getenv("USDA_API_KEY") or "DEMO_KEY"
    url = f"https://api.nal.usda.gov/fdc/v1/food/{fdc_id}"

    try:
        response = requests.get(url, params={"api_key": api_key}, timeout=15)
        response.raise_for_status()
    except requests.RequestException:
        raise RuntimeError(f"USDA request failed for {food_name}.") from None

    try:
        food_data = response.json()
    except ValueError:
        raise RuntimeError(f"USDA returned unreadable data for {food_name}.") from None

    if not isinstance(food_data, dict):
        raise RuntimeError(f"USDA returned an invalid food record for {food_name}.")

    nutrients = food_data.get("foodNutrients")
    if not isinstance(nutrients, list):
        raise RuntimeError(f"USDA returned no usable nutrient list for {food_name}.")

    for entry in nutrients:
        # Skip entries that are missing the expected nutrient details.
        if not isinstance(entry, dict):
            continue
        nutrient = entry.get("nutrient")
        if not isinstance(nutrient, dict):
            continue

        # Nutrient ID 1008 is energy in kilocalories.
        unit = str(nutrient.get("unitName", "")).upper()
        if nutrient.get("id") == 1008 and unit == "KCAL":
            amount = entry.get("amount")

            # The amount must be a valid number before we use it in the formula.
            if type(amount) in (int, float) and math.isfinite(amount) and amount >= 0:
                return portion_calories(grams, amount)

    return None


def total_calories(meal):
    """Print the calories for each food and the total for the meal.

    meal contains (food_name, grams) pairs. Return the sum for the foods
    successfully counted and print "Partial total" if any food was skipped.
    """
    total = 0.0
    complete = True

    for food_name, grams in meal:
        try:
            calories = calories_for_food(food_name, grams)
        except RuntimeError as error:
            print(f"Warning: {error}")
            complete = False
            continue

        if calories is None:
            print(f"Warning: No USDA calorie value for {food_name}.")
            complete = False
            continue

        # Keep the full value for addition and round only when printing.
        total += calories
        print(f"{food_name} ({grams:g} g): {calories:.1f} kcal")

    label = "Total calories" if complete else "Partial total"
    print(f"{label}: {total:.1f} kcal")
    return total


def main():
    """Run the calorie lookup on a sample meal."""
    # These are your demo estimates. Use the foods and edible weights
    meal = [
        ("apple", 150),     # About one small apple with skin
        ("banana", 120),    # About one medium peeled banana
        ("broccoli", 100),  # Roughly one cup of chopped raw broccoli
    ]   
    meal = [
        ("steak", 230), #about a single beef fillet
        ("rice", )
      
    
    total_calories(meal)


if __name__ == "__main__":
    main()