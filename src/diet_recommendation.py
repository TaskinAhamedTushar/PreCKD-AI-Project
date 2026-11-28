
"""
AI-Driven Personalized Dietary Recommendation System
Research Prototype - NHANES 2017-2018

Features:
- BMI calculation
- Daily calorie estimation
- General protein reference
- Food guidance
- Fixed-portion meal planning
- Meal-wise nutrient breakdown
- Daily nutrient calculation
- Nutritional validation
- Clinical marker screening
- Food database structural validation

Research prototype only.
Not a clinical diagnosis or medical prescription.
"""

from math import isfinite
from numbers import Real

from src.food_database import get_food_database


# =====================================================
# 1. INPUT VALIDATION
# =====================================================

def validate_positive_number(value, field_name):
    """Validate a finite positive numeric value."""

    if (
        isinstance(value, bool)
        or not isinstance(value, Real)
        or not isfinite(value)
        or value <= 0
    ):
        raise ValueError(
            f"{field_name} must be a finite positive number."
        )


def validate_non_negative_number(value, field_name):
    """Validate a finite non-negative numeric value."""

    if (
        isinstance(value, bool)
        or not isinstance(value, Real)
        or not isfinite(value)
        or value < 0
    ):
        raise ValueError(
            f"{field_name} must be a finite non-negative number."
        )


# =====================================================
# 2. BMI CALCULATION
# =====================================================

def calculate_bmi(weight_kg, height_cm):

    validate_positive_number(weight_kg, "Weight")
    validate_positive_number(height_cm, "Height")

    height_m = height_cm / 100

    return round(weight_kg / (height_m ** 2), 2)


# =====================================================
# 3. DAILY CALORIE ESTIMATION
# =====================================================

def calculate_daily_calories(
    weight_kg,
    height_cm,
    age,
    gender
):
    """
    Mifflin-St Jeor equation.

    Sedentary activity factor = 1.2.

    This is an estimated energy requirement,
    not a measured calorie requirement.
    """

    validate_positive_number(weight_kg, "Weight")
    validate_positive_number(height_cm, "Height")
    validate_positive_number(age, "Age")

    if not isinstance(gender, str):
        raise ValueError("Gender must be a string.")

    gender = gender.strip().lower()

    if gender == "male":

        bmr = (
            10 * weight_kg
            + 6.25 * height_cm
            - 5 * age
            + 5
        )

    elif gender == "female":

        bmr = (
            10 * weight_kg
            + 6.25 * height_cm
            - 5 * age
            - 161
        )

    else:
        raise ValueError(
            "Gender must be male or female."
        )

    return round(bmr * 1.2)


# =====================================================
# 4. GENERAL PROTEIN REFERENCE
# =====================================================

def calculate_protein_range(weight_kg):

    validate_positive_number(weight_kg, "Weight")

    return {
        "minimum_g_per_day": round(
            weight_kg * 0.8, 1
        ),
        "maximum_g_per_day": round(
            weight_kg * 1.0, 1
        )
    }


# =====================================================
# 5. BMI CATEGORY
# =====================================================

def assess_bmi(bmi):

    validate_positive_number(bmi, "BMI")

    if bmi < 18.5:
        return "Below standard adult BMI range"

    elif bmi < 25:
        return "Within standard adult BMI range"

    elif bmi < 30:
        return "Above standard adult BMI range"

    return "High BMI range"


# =====================================================
# 6. FOOD GUIDANCE
# =====================================================

def get_food_guidance():

    return {
        "suggested_foods": [
            "Fresh vegetables",
            "Seasonal fruits",
            "Whole grains",
            "Appropriate portions of fish",
            "Eggs",
            "Fresh home-cooked meals"
        ],

        "foods_to_limit": [
            "Highly processed foods",
            "Excessively salty snacks",
            "Processed meat",
            "Sugary drinks",
            "Foods with excessive added salt"
        ],

        "important_note": (
            "Potassium and phosphorus restrictions are not "
            "automatically required for every person. They depend "
            "on laboratory results, kidney function and "
            "qualified clinical assessment."
        )
    }


# =====================================================
# 7. GENERAL TEXT MEAL PLAN
# =====================================================

def create_meal_plan():

    return {
        "breakfast": [
            "Oatmeal or whole-grain roti",
            "One egg",
            "A suitable seasonal fruit"
        ],

        "lunch": [
            "Moderate portion of rice",
            "Freshly prepared fish or another protein source",
            "Cooked vegetables",
            "Fresh salad"
        ],

        "afternoon_snack": [
            "One suitable seasonal fruit",
            "Unsalted homemade snack"
        ],

        "dinner": [
            "Roti or moderate portion of rice",
            "Vegetables",
            "A suitable protein source"
        ]
    }


# =====================================================
# 8. FOOD DATABASE LOOKUP
# =====================================================

def get_food_lookup():

    foods = get_food_database()

    if not foods:
        raise ValueError("Food database is empty.")

    lookup = {}

    required_fields = [
        "food",
        "serving_g",
        "calories",
        "protein_g",
        "sodium_mg",
        "potassium_mg",
        "phosphorus_mg"
    ]

    for item in foods:

        if not isinstance(item, dict):
            raise ValueError(
                "Every food database entry must be a dictionary."
            )

        for field in required_fields:

            if field not in item:
                raise ValueError(
                    f"Missing field '{field}' in food database."
                )

        food_name = item["food"]

        if (
            not isinstance(food_name, str)
            or not food_name.strip()
        ):
            raise ValueError(
                "Invalid food name in database."
            )

        normalized_name = food_name.strip().casefold()

        if normalized_name in lookup:
            raise ValueError(
                f"Duplicate food entry: {food_name}"
            )

        validate_positive_number(
            item["serving_g"],
            f"{food_name} serving size"
        )

        for nutrient in required_fields[2:]:

            validate_non_negative_number(
                item[nutrient],
                f"{food_name} {nutrient}"
            )

        lookup[normalized_name] = item

    return lookup


# =====================================================
# 9. FIXED-PORTION QUANTIFIED MEAL PLAN
# =====================================================

def create_quantified_meal_plan(
    target_calories=1815.5
):
    """
    Illustrative fixed-portion meal plan.

    Quantities are multiples of database serving sizes.

    No automatic calorie scaling is applied.

    target_calories is retained for compatibility.
    It does not change the meal portions.

    Not a clinical dietary prescription.
    """

    validate_positive_number(
        target_calories,
        "Target calories"
    )

    meal_plan = {

        "breakfast": {
            "Whole Wheat Roti": 2,
            "Boiled Egg": 1,
            "Apple": 1
        },

        "lunch": {
            "White Rice (cooked)": 3,
            "Chicken Breast (cooked)": 0.8,
            "Cabbage (cooked)": 1,
            "Cucumber": 1
        },

        "afternoon_snack": {
            "Apple": 1,
            "Whole Wheat Roti": 1
        },

        "dinner": {
            "White Rice (cooked)": 3,
            "Chicken Breast (cooked)": 0.8,
            "Carrot (cooked)": 1,
            "Cabbage (cooked)": 1
        }
    }

    food_lookup = get_food_lookup()

    for meal_name, foods in meal_plan.items():

        for food_name, servings in foods.items():

            normalized_name = food_name.strip().casefold()

            if normalized_name not in food_lookup:
                raise ValueError(
                    f"Food not found: {food_name}"
                )

            validate_positive_number(
                servings,
                f"{meal_name} serving quantity for {food_name}"
            )

    return meal_plan


# =====================================================
# 10. SINGLE MEAL NUTRIENT CALCULATION
# =====================================================

def calculate_meal_nutrients(food_items):

    if not isinstance(food_items, dict):
        raise ValueError(
            "Food items must be a dictionary."
        )

    food_lookup = get_food_lookup()

    totals = {
        "calories": 0.0,
        "protein_g": 0.0,
        "sodium_mg": 0.0,
        "potassium_mg": 0.0,
        "phosphorus_mg": 0.0
    }

    for food_name, servings in food_items.items():

        if not isinstance(food_name, str):
            raise ValueError(
                "Food name must be a string."
            )

        normalized_name = food_name.strip().casefold()

        if normalized_name not in food_lookup:
            raise ValueError(
                f"Food not found: {food_name}"
            )

        validate_non_negative_number(
            servings,
            f"Serving quantity for {food_name}"
        )

        food = food_lookup[normalized_name]

        for nutrient in totals:

            totals[nutrient] += (
                food[nutrient] * servings
            )

    return {
        key: round(value, 2)
        for key, value in totals.items()
    }


# =====================================================
# 11. DAILY NUTRIENT CALCULATION
# =====================================================

def calculate_daily_nutrients(daily_meals):

    if not isinstance(daily_meals, dict):
        raise ValueError(
            "Daily meals must be a dictionary."
        )

    daily_totals = {
        "calories": 0.0,
        "protein_g": 0.0,
        "sodium_mg": 0.0,
        "potassium_mg": 0.0,
        "phosphorus_mg": 0.0
    }

    for meal_name, food_items in daily_meals.items():

        if not isinstance(food_items, dict):
            raise ValueError(
                f"Invalid meal structure: {meal_name}"
            )

        meal_totals = calculate_meal_nutrients(
            food_items
        )

        for nutrient in daily_totals:

            daily_totals[nutrient] += (
                meal_totals[nutrient]
            )

    return {
        key: round(value, 2)
        for key, value in daily_totals.items()
    }


# =====================================================
# 12. QUANTIFIED DAILY NUTRIENT CALCULATION
# =====================================================

def calculate_quantified_daily_nutrients(
    meal_plan=None
):
    """
    Calculate daily nutrient totals.

    Serving quantities are multiples of database serving sizes.
    """

    if meal_plan is None:
        meal_plan = create_quantified_meal_plan()

    if not isinstance(meal_plan, dict):
        raise ValueError(
            "Meal plan must be a dictionary."
        )

    return calculate_daily_nutrients(meal_plan)


# =====================================================
# 13. MEAL-WISE NUTRIENT BREAKDOWN
# =====================================================

def calculate_meal_nutrient_breakdown(meal_plan):
    """
    Calculate individual nutrient totals for each meal.

    Also returns serving quantities and estimated food weights.
    """

    if not isinstance(meal_plan, dict):
        raise ValueError(
            "Meal plan must be a dictionary."
        )

    food_lookup = get_food_lookup()

    breakdown = {}

    for meal_name, foods in meal_plan.items():

        if not isinstance(foods, dict):
            raise ValueError(
                f"Invalid meal structure: {meal_name}"
            )

        meal_details = {}

        for food_name, servings in foods.items():

            if not isinstance(food_name, str):
                raise ValueError(
                    "Food name must be a string."
                )

            normalized_name = food_name.strip().casefold()

            if normalized_name not in food_lookup:
                raise ValueError(
                    f"Food not found: {food_name}"
                )

            validate_non_negative_number(
                servings,
                f"{meal_name}: {food_name} servings"
            )

            food = food_lookup[normalized_name]

            meal_details[food_name] = {
                "servings": servings,

                "quantity_g": round(
                    servings * food["serving_g"],
                    2
                )
            }

        breakdown[meal_name] = {
            "foods": meal_details,

            "totals": calculate_meal_nutrients(foods)
        }

    return breakdown


# =====================================================
# 14. IMPROVED NUTRITIONAL VALIDATION
# =====================================================

def validate_nutritional_plan(
    target_calories,
    protein_reference,
    nutrient_totals
):
    """
    Numerical validation of the illustrative meal plan.

    This does not establish clinical dietary suitability.
    """

    validate_positive_number(
        target_calories,
        "Target calories"
    )

    if not isinstance(protein_reference, dict):
        raise ValueError(
            "Protein reference must be a dictionary."
        )

    if not isinstance(nutrient_totals, dict):
        raise ValueError(
            "Nutrient totals must be a dictionary."
        )

    required_nutrients = [
        "calories",
        "protein_g",
        "sodium_mg",
        "potassium_mg",
        "phosphorus_mg"
    ]

    for nutrient in required_nutrients:

        if nutrient not in nutrient_totals:
            raise ValueError(
                f"Missing nutrient total: {nutrient}"
            )

        validate_non_negative_number(
            nutrient_totals[nutrient],
            nutrient
        )

    # ---------------------------------
    # Calorie validation
    # ---------------------------------

    actual_calories = nutrient_totals["calories"]

    calorie_difference = round(
        actual_calories - target_calories,
        2
    )

    calorie_difference_percent = round(
        (calorie_difference / target_calories) * 100,
        2
    )

    if abs(calorie_difference_percent) <= 5:

        calorie_status = (
            "Within 5% of estimated target"
        )

    elif calorie_difference < 0:

        calorie_status = (
            "Below estimated calorie target"
        )

    else:

        calorie_status = (
            "Above estimated calorie target"
        )

    # ---------------------------------
    # Protein validation
    # ---------------------------------

    if (
        "minimum_g_per_day" not in protein_reference
        or "maximum_g_per_day" not in protein_reference
    ):
        raise ValueError(
            "Protein reference is incomplete."
        )

    protein_minimum = protein_reference[
        "minimum_g_per_day"
    ]

    protein_maximum = protein_reference[
        "maximum_g_per_day"
    ]

    validate_positive_number(
        protein_minimum,
        "Protein minimum"
    )

    validate_positive_number(
        protein_maximum,
        "Protein maximum"
    )

    if protein_minimum > protein_maximum:
        raise ValueError(
            "Protein minimum cannot exceed maximum."
        )

    actual_protein = nutrient_totals["protein_g"]

    if actual_protein < protein_minimum:

        protein_status = (
            "Below general reference range"
        )

    elif actual_protein > protein_maximum:

        protein_status = (
            "Above general reference range"
        )

    else:

        protein_status = (
            "Within general reference range"
        )

    # ---------------------------------
    # Nutritional observations
    # ---------------------------------

    observations = []

    if calorie_difference < 0:

        observations.append(
            "Meal plan calories are below the estimated target."
        )

    elif calorie_difference > 0:

        observations.append(
            "Meal plan calories are above the estimated target."
        )

    if protein_status == "Above general reference range":

        observations.append(
            "Meal plan protein exceeds the general reference range."
        )

    elif protein_status == "Below general reference range":

        observations.append(
            "Meal plan protein is below the general reference range."
        )

    if not observations:

        observations.append(
            "Calorie and protein values are within the selected "
            "general numerical comparison ranges."
        )

    return {

        "estimated_calorie_target": target_calories,

        "meal_plan_calories": actual_calories,

        "calorie_difference": calorie_difference,

        "calorie_difference_percent": (
            calorie_difference_percent
        ),

        "calorie_status": calorie_status,

        "protein_reference_minimum_g": protein_minimum,

        "protein_reference_maximum_g": protein_maximum,

        "meal_plan_protein_g": actual_protein,

        "protein_status": protein_status,

        "observations": observations,

        "clinical_note": (
            "Calorie and protein comparisons are numerical "
            "prototype checks. They do not establish clinical "
            "dietary suitability. Meal portions require "
            "independent nutritional and clinical review."
        ),

        "nutrient_data_note": (
            "Calculated nutrient values depend on the accuracy "
            "of the food database, serving sizes and food "
            "preparation methods. Source verification is required."
        )
    }


# =====================================================
# 15. GENERATE DIET RECOMMENDATION
# =====================================================

def generate_diet_recommendation(
    age,
    gender,
    weight_kg,
    height_cm
):

    validate_positive_number(age, "Age")
    validate_positive_number(weight_kg, "Weight")
    validate_positive_number(height_cm, "Height")

    # ---------------------------------
    # Patient assessment
    # ---------------------------------

    bmi = calculate_bmi(
        weight_kg,
        height_cm
    )

    calories = calculate_daily_calories(
        weight_kg,
        height_cm,
        age,
        gender
    )

    protein = calculate_protein_range(
        weight_kg
    )

    # ---------------------------------
    # Food guidance
    # ---------------------------------

    food_guidance = get_food_guidance()

    meal_plan = create_meal_plan()

    # ---------------------------------
    # Quantified meal plan
    # ---------------------------------

    quantified_meal_plan = create_quantified_meal_plan(
        target_calories=calories
    )

    # ---------------------------------
    # Daily nutrient calculation
    # ---------------------------------

    daily_nutrient_totals = (
        calculate_quantified_daily_nutrients(
            quantified_meal_plan
        )
    )

    # ---------------------------------
    # Meal-wise nutrient breakdown
    # ---------------------------------

    meal_nutrient_breakdown = (
        calculate_meal_nutrient_breakdown(
            quantified_meal_plan
        )
    )

    # ---------------------------------
    # Nutritional validation
    # ---------------------------------

    nutritional_validation = validate_nutritional_plan(
        target_calories=calories,
        protein_reference=protein,
        nutrient_totals=daily_nutrient_totals
    )

    # ---------------------------------
    # Food database status
    # ---------------------------------

    food_lookup = get_food_lookup()

    food_data_status = {}

    for food in food_lookup.values():

        food_data_status[food["food"]] = food.get(
            "data_status",
            "Not specified"
        )

    # ---------------------------------
    # Research limitations
    # ---------------------------------

    medical_safety = (
        "This is an educational dietary estimate, not a "
        "medical prescription. Individual kidney-health "
        "recommendations require eGFR, UACR, blood tests, "
        "medical history and qualified clinical review. "
        "Food nutrient values are subject to source verification. "
        "The meal plan uses illustrative fixed portions and "
        "does not automatically personalize food quantities "
        "according to clinical requirements."
    )

    return {

        "patient_profile": {
            "age": age,
            "gender": gender,
            "weight_kg": weight_kg,
            "height_cm": height_cm
        },

        "nutritional_assessment": {
            "bmi": bmi,
            "bmi_category": assess_bmi(bmi),
            "estimated_daily_calories": calories,
            "general_protein_reference": protein
        },

        "food_guidance": food_guidance,

        "suggested_meal_plan": meal_plan,

        "quantified_meal_plan": quantified_meal_plan,

        "daily_nutrient_totals": daily_nutrient_totals,

        "meal_nutrient_breakdown": meal_nutrient_breakdown,

        "nutritional_validation": nutritional_validation,

        "food_data_status": food_data_status,

        "medical_safety": medical_safety
    }


# =====================================================
# 16. CLINICAL MARKER SCREENING
# =====================================================

def assess_clinical_markers(
    potassium=None,
    phosphorus=None,
    sodium=None,
    albumin=None,
    calcium=None,
    glucose=None,
    uacr=None
):
    """
    Illustrative marker screening.

    Expected units:
    - Potassium: mmol/L
    - Phosphorus: mg/dL
    - Sodium: mmol/L
    - Albumin: g/dL
    - Calcium: mg/dL
    - Glucose: mg/dL
    - UACR: mg/g

    Reference intervals are illustrative adult ranges.
    They are not universal diagnostic criteria.
    """

    alerts = []

    marker_ranges = {
        "potassium": (
            potassium, 3.5, 5.0, "Blood potassium"
        ),
        "phosphorus": (
            phosphorus, 2.5, 4.5, "Blood phosphorus"
        ),
        "sodium": (
            sodium, 135, 145, "Blood sodium"
        ),
        "albumin": (
            albumin, 3.5, 5.0, "Serum albumin"
        ),
        "calcium": (
            calcium, 8.5, 10.5, "Serum calcium"
        )
    }

    for marker_name, (
        value,
        lower,
        upper,
        label
    ) in marker_ranges.items():

        if value is None:
            continue

        validate_non_negative_number(
            value,
            marker_name
        )

        if value < lower or value > upper:

            alerts.append(
                f"{label} is outside the illustrative adult "
                f"reference range ({lower}-{upper}). "
                "Clinical review is needed."
            )

    if glucose is not None:

        validate_non_negative_number(
            glucose,
            "Glucose"
        )

        if glucose >= 126:

            alerts.append(
                "Glucose is at or above 126 mg/dL. If this is "
                "a fasting measurement, it may require diabetes "
                "assessment and confirmatory testing."
            )

    if uacr is not None:

        validate_non_negative_number(
            uacr,
            "UACR"
        )

        if uacr >= 30:

            alerts.append(
                "UACR is at or above 30 mg/g. This indicates "
                "albuminuria on this measurement, not a CKD "
                "diagnosis. Persistence must be assessed."
            )

    if not alerts:

        alerts.append(
            "No out-of-range marker was identified among "
            "the supplied values. This does not rule out disease."
        )

    return alerts


# =====================================================
# 17. FOOD NUTRIENT ANALYSIS
# =====================================================

def analyze_food_nutrients():

    foods = get_food_database()

    print("\nFOOD NUTRIENT ANALYSIS")
    print("=" * 45)

    for item in foods:

        print(
            f"\nFood: {item['food']}"
            f"\nServing: {item['serving_g']} g"
            f"\nCalories: {item['calories']} kcal"
            f"\nProtein: {item['protein_g']} g"
            f"\nSodium: {item['sodium_mg']} mg"
            f"\nPotassium: {item['potassium_mg']} mg"
            f"\nPhosphorus: {item['phosphorus_mg']} mg"
            f"\nSource: {item.get('source', 'Not specified')}"
            f"\nStatus: {item.get('data_status', 'Not specified')}"
        )

    return foods


# =====================================================
# 18. FOOD RECOMMENDATION FILTER
# =====================================================

def recommend_foods(max_calories=None):

    if max_calories is not None:

        validate_non_negative_number(
            max_calories,
            "Maximum calories"
        )

    foods = get_food_database()

    return [
        food for food in foods
        if (
            max_calories is None
            or food["calories"] <= max_calories
        )
    ]


# =====================================================
# 19. BASIC TESTS
# =====================================================

if __name__ == "__main__":

    print("\nDIET RECOMMENDATION SYSTEM TEST")
    print("=" * 55)

    result = generate_diet_recommendation(
        age=25,
        gender="male",
        weight_kg=65,
        height_cm=170
    )

    print("\nNUTRITIONAL ASSESSMENT")
    print(
        result["nutritional_assessment"]
    )

    print("\nQUANTIFIED MEAL PLAN")

    for meal_name, foods in (
        result["quantified_meal_plan"].items()
    ):

        print(f"\n{meal_name.upper()}")

        for food_name, servings in foods.items():

            food = get_food_lookup()[
                food_name.strip().casefold()
            ]

            quantity_g = (
                servings * food["serving_g"]
            )

            print(
                f"{food_name}: {quantity_g:.0f} g"
            )

    print("\nMEAL-WISE NUTRIENT BREAKDOWN")

    for meal_name, details in (
        result["meal_nutrient_breakdown"].items()
    ):

        print(f"\n{meal_name.upper()}")

        print("Foods:")

        for food_name, food_details in (
            details["foods"].items()
        ):

            print(
                f"{food_name}: "
                f"{food_details['servings']} serving(s), "
                f"{food_details['quantity_g']} g"
            )

        print("Nutrients:")
        print(details["totals"])

    print("\nDAILY NUTRIENT TOTALS")

    print(
        result["daily_nutrient_totals"]
    )

    print("\nNUTRITIONAL VALIDATION")

    print(
        result["nutritional_validation"]
    )

    print("\nCLINICAL MARKER TEST")

    print(
        assess_clinical_markers(
            potassium=4.2,
            phosphorus=3.5,
            sodium=140,
            albumin=4.0,
            calcium=9.2,
            glucose=95,
            uacr=35
        )
    )

    print("\nFOOD DATABASE TEST")

    print(
        "Total foods:",
        len(get_food_database())
    )

    print("\nFOOD DATABASE STRUCTURAL VALIDATION")

    get_food_lookup()

    print(
        "Food database structure: PASSED"
    )

    print("\nALL TESTS COMPLETED")
