
"""
FOOD NUTRIENT DATABASE
AI-Driven Personalized Dietary Recommendation System

Research prototype only.

Nutrient values are candidate reference values.
Verify against the exact USDA FoodData Central records
and preparation methods before clinical or research use.
"""

from copy import deepcopy
from math import isfinite


# =====================================================
# 1. FOOD DATABASE
# =====================================================

FOOD_DATABASE = [

    {
        "food": "White Rice (cooked)",
        "serving_g": 100,
        "calories": 130,
        "protein_g": 2.7,
        "sodium_mg": 1,
        "potassium_mg": 35,
        "phosphorus_mg": 43,
        "preparation": "Cooked, unsalted",
        "source": "USDA FoodData Central, SR Legacy",
        "source_id": "FDC ID 169757",
        "data_status": "Candidate values; exact record verification pending"
    },

    {
        "food": "Whole Wheat Roti",
        "serving_g": 40,
        "calories": 102,
        "protein_g": 3.96,
        "sodium_mg": 0.60,
        "potassium_mg": 108.90,
        "phosphorus_mg": 107.10,
        "preparation": (
            "Homemade; prepared using 30 g whole-wheat "
            "flour and water; no added oil or salt"
        ),
        "source": (
            "USDA FoodData Central, SR Legacy, "
            "whole-grain wheat flour; recipe-derived calculation"
        ),
        "source_id": "FDC ID 168893; NDB Number 20080",
        "data_status": (
            "Recipe-based estimate; flour nutrient values are "
            "USDA sourced; cooked roti yield and local recipe "
            "verification pending"
        )
    },

    {
        "food": "Boiled Egg",
        "serving_g": 50,
        "calories": 78,
        "protein_g": 6.3,
        "sodium_mg": 62,
        "potassium_mg": 63,
        "phosphorus_mg": 86,
        "preparation": "Hard-boiled, whole egg",
        "source": "USDA FoodData Central, SR Legacy",
        "source_id": "FDC ID 173424",
        "data_status": "Candidate values; exact record verification pending"
    },

    {
        "food": "Apple",
        "serving_g": 100,
        "calories": 52,
        "protein_g": 0.3,
        "sodium_mg": 1,
        "potassium_mg": 107,
        "phosphorus_mg": 11,
        "preparation": "Raw, with skin",
        "source": "USDA FoodData Central, SR Legacy",
        "source_id": "FDC ID 171688",
        "data_status": "Candidate values; exact record verification pending"
    },

    {
        "food": "Cabbage (cooked)",
        "serving_g": 100,
        "calories": 23,
        "protein_g": 1.3,
        "sodium_mg": 8,
        "potassium_mg": 196,
        "phosphorus_mg": 33,
        "preparation": "Cooked, boiled, drained, without salt",
        "source": "USDA FoodData Central, SR Legacy",
        "source_id": "FDC ID 169976",
        "data_status": "Candidate values; exact record verification pending"
    },

    {
        "food": "Cucumber",
        "serving_g": 100,
        "calories": 14,
        "protein_g": 0.6,
        "sodium_mg": 2,
        "potassium_mg": 170,
        "phosphorus_mg": 23.2,
        "preparation": "Raw, with peel",
        "source": "USDA FoodData Central, Foundation Foods",
        "source_id": "FDC ID 2346406",
        "data_status": "Candidate values; exact record verification pending"
    },

    {
        "food": "Chicken Breast (cooked)",
        "serving_g": 100,
        "calories": 165,
        "protein_g": 31.02,
        "sodium_mg": 74,
        "potassium_mg": 256,
        "phosphorus_mg": 228,
        "preparation": "Cooked, roasted, meat only",
        "source": "USDA FoodData Central, SR Legacy",
        "source_id": "FDC ID 171477",
        "data_status": "Candidate values; exact record verification pending"
    },

    {
        "food": "Carrot (cooked)",
        "serving_g": 100,
        "calories": 35,
        "protein_g": 0.76,
        "sodium_mg": 58,
        "potassium_mg": 235,
        "phosphorus_mg": 30,
        "preparation": "Cooked, boiled, drained, without salt",
        "source": "USDA FoodData Central, SR Legacy",
        "source_id": "FDC ID 170394",
        "data_status": "Candidate values; exact record verification pending"
    }

]


# =====================================================
# 2. GET FOOD DATABASE
# =====================================================

def get_food_database():
    """Return a copy of the food database."""
    return deepcopy(FOOD_DATABASE)


# =====================================================
# 3. GET FOOD BY NAME
# =====================================================

def get_food_by_name(food_name):
    """Find a food by its exact name."""

    for item in FOOD_DATABASE:
        if item["food"].casefold() == food_name.casefold():
            return deepcopy(item)

    return None


# =====================================================
# 4. CALCULATE NUTRIENTS BY SERVING
# =====================================================

def calculate_food_nutrients(food_name, servings=1):
    """
    Calculate nutrients for the requested number of servings.

    One serving is defined by serving_g in the database.
    """

    if isinstance(servings, bool) or not isinstance(
        servings, (int, float)
    ):
        raise ValueError("Servings must be numeric.")

    if not isfinite(servings) or servings <= 0:
        raise ValueError("Servings must be greater than zero.")

    food = get_food_by_name(food_name)

    if food is None:
        raise ValueError(f"Food not found: {food_name}")

    nutrient_fields = [
        "calories",
        "protein_g",
        "sodium_mg",
        "potassium_mg",
        "phosphorus_mg"
    ]

    result = {
        "food": food["food"],
        "servings": servings,
        "total_weight_g": food["serving_g"] * servings
    }

    for field in nutrient_fields:
        result[field] = round(food[field] * servings, 2)

    return result


# =====================================================
# 5. DATABASE STRUCTURAL VALIDATION
# =====================================================

def validate_food_database():

    required_fields = [
        "food",
        "serving_g",
        "calories",
        "protein_g",
        "sodium_mg",
        "potassium_mg",
        "phosphorus_mg",
        "preparation",
        "source",
        "source_id",
        "data_status"
    ]

    numeric_fields = [
        "serving_g",
        "calories",
        "protein_g",
        "sodium_mg",
        "potassium_mg",
        "phosphorus_mg"
    ]

    errors = []
    seen_foods = set()

    for index, item in enumerate(FOOD_DATABASE, start=1):

        for field in required_fields:
            if field not in item:
                errors.append(
                    f"Food {index}: Missing field '{field}'"
                )

        food_name = item.get("food")

        if not isinstance(food_name, str) or not food_name.strip():
            errors.append(
                f"Food {index}: Invalid food name"
            )
        else:
            normalized_name = food_name.strip().casefold()

            if normalized_name in seen_foods:
                errors.append(
                    f"Food {index}: Duplicate food name"
                )

            seen_foods.add(normalized_name)

        for field in numeric_fields:

            if field not in item:
                continue

            value = item[field]

            if (
                isinstance(value, bool)
                or not isinstance(value, (int, float))
            ):
                errors.append(
                    f"Food {index}: {field} must be numeric"
                )
                continue

            if not isfinite(value) or value < 0:
                errors.append(
                    f"Food {index}: Invalid value for {field}"
                )

        serving = item.get("serving_g")

        if (
            isinstance(serving, (int, float))
            and not isinstance(serving, bool)
            and isfinite(serving)
            and serving <= 0
        ):
            errors.append(
                f"Food {index}: Serving size must be positive"
            )

        for field in [
            "preparation",
            "source",
            "source_id",
            "data_status"
        ]:
            value = item.get(field)

            if not isinstance(value, str) or not value.strip():
                errors.append(
                    f"Food {index}: Invalid text field '{field}'"
                )

    return errors


# =====================================================
# 6. PRINT FOOD DATABASE
# =====================================================

def print_food_database():

    print("\nFOOD NUTRIENT DATABASE")
    print("=" * 65)

    for item in FOOD_DATABASE:

        print("\nFood:", item["food"])
        print("Serving:", item["serving_g"], "g")
        print("Calories:", item["calories"], "kcal")
        print("Protein:", item["protein_g"], "g")
        print("Sodium:", item["sodium_mg"], "mg")
        print("Potassium:", item["potassium_mg"], "mg")
        print("Phosphorus:", item["phosphorus_mg"], "mg")
        print("Preparation:", item["preparation"])
        print("Source:", item["source"])
        print("Source ID:", item["source_id"])
        print("Status:", item["data_status"])


# =====================================================
# 7. MAIN TEST
# =====================================================

if __name__ == "__main__":

    print("=" * 65)
    print("FOOD DATABASE VALIDATION")
    print("=" * 65)

    errors = validate_food_database()

    if errors:
        print("\nSTRUCTURAL VALIDATION: FAILED")

        for error in errors:
            print("-", error)

    else:
        print("\nSTRUCTURAL VALIDATION: PASSED")

    print_food_database()

    print("\n" + "=" * 65)
    print("TOTAL FOODS:", len(FOOD_DATABASE))
    print("STRUCTURAL ERRORS:", len(errors))
    print("DATABASE TEST COMPLETED")
    print("=" * 65)

    if not errors:
        print("\nSAMPLE NUTRIENT CALCULATION")

        sample = calculate_food_nutrients(
            "White Rice (cooked)",
            servings=2
        )

        print(sample)
