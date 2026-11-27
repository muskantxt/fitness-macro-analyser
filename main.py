"""
Personal Fitness & Macro Analyzer
Course : Computational Thinking and Programming (2026CSAE100)

A command-line program that calculates a user's BMR, TDEE, calorie target
and macro targets (Mifflin-St Jeor formula), stores meal logs in a CSV file,
and compares the daily intake with the targets using a rule-based engine.

Modules (as per project proposal):
    Module 1 - Biometric Profile Setup        (Anushka)
    Module 2 - Macro Allocator Engine         (Anushka)
    Module 3 - CSV Meal Logging & Storage     (Riddhish, Muskan)
    Module 4 - Daily Summary & Analytics      (Johan)
    Module 5 - Input Validator & Handler      (Muskan, Johan)

Only the standard library is used (csv, os, datetime).
"""

import csv
import os
from datetime import date

# ----------------------------------------------------------------------
# Constants
# ----------------------------------------------------------------------
PROFILE_FILE = "profile.csv"        # stores ONE profile  (written with 'w')
MEAL_FILE = "fitness_data.csv"      # stores MANY meals   (written with 'a')

PROFILE_FIELDS = ["Name", "Age", "Weight", "Height", "Gender", "Activity",
                  "Goal", "BMR", "TDEE", "Target_Calories",
                  "Protein_g", "Carbs_g", "Fat_g"]
MEAL_FIELDS = ["Date", "Meal", "Calories", "Protein", "Carbs", "Fat"]

# Activity level -> multiplier (used in TDEE)
ACTIVITY_MULTIPLIERS = {
    1: 1.2,     # Sedentary
    2: 1.375,   # Lightly active
    3: 1.55,    # Moderately active
    4: 1.725,   # Very active
    5: 1.9,     # Extra active
}

# Goal -> calorie adjustment applied on top of TDEE
GOAL_ADJUSTMENT = {1: -500, 2: 0, 3: 300}
GOAL_NAMES = {1: "Lose Weight", 2: "Maintain Weight", 3: "Gain Muscle"}

# Goal -> (protein %, carbs %, fat %)  (each row totals 100%)
MACRO_SPLIT = {
    1: (0.30, 0.40, 0.30),   # Weight loss
    2: (0.25, 0.50, 0.25),   # Maintenance
    3: (0.30, 0.45, 0.25),   # Muscle gain
}

# Energy per gram of each macronutrient (kcal/g)
KCAL_PROTEIN = 4
KCAL_CARBS = 4
KCAL_FAT = 9


# ----------------------------------------------------------------------
# Module 5 - Input Validator & Handler
# ----------------------------------------------------------------------
def get_number(prompt, low, high):
    """Keep asking until the user enters a number between low and high."""
    while True:
        try:
            value = float(input(prompt))
            if low <= value <= high:
                return value
            print(f"  Please enter a value between {low} and {high}.")
        except ValueError:
            print("  Invalid input! Please enter a number.")


def get_choice(prompt, low, high):
    """Keep asking until the user picks a whole number from low to high."""
    while True:
        try:
            choice = int(input(prompt))
            if low <= choice <= high:
                return choice
            print(f"  Please choose between {low} and {high}.")
        except ValueError:
            print("  Invalid input! Please enter a whole number.")


def get_text(prompt):
    """Keep asking until the user types something (not empty)."""
    while True:
        text = input(prompt).strip()
        if text != "":
            return text
        print("  This field cannot be empty.")


def get_gender():
    """Accept only M or F."""
    while True:
        g = input("Enter gender (M/F): ").strip().upper()
        if g in ("M", "F"):
            return g
        print("  Please enter M or F.")


# ----------------------------------------------------------------------
# Module 2 - Macro Allocator Engine
# ----------------------------------------------------------------------
def calculate_bmr(weight, height, age, gender):
    """Mifflin-St Jeor equation."""
    bmr = (10 * weight) + (6.25 * height) - (5 * age)
    if gender == "M":
        bmr += 5
    else:
        bmr -= 161
    return bmr


def calculate_tdee(bmr, activity_level):
    """TDEE = BMR x activity multiplier."""
    return bmr * ACTIVITY_MULTIPLIERS.get(activity_level, 1.2)


def get_macro_recommendations(target_calories, goal):
    """Convert target calories into grams of protein, carbs and fat."""
    protein_pct, carbs_pct, fat_pct = MACRO_SPLIT[goal]
    return {
        "protein": round(target_calories * protein_pct / KCAL_PROTEIN),
        "carbs": round(target_calories * carbs_pct / KCAL_CARBS),
        "fat": round(target_calories * fat_pct / KCAL_FAT),
    }


# ----------------------------------------------------------------------
# Module 1 - Biometric Profile Setup  (CSV write mode 'w')
# ----------------------------------------------------------------------
def create_profile():
    print("\n--- Create Profile ---")
    name = get_text("Enter your name: ")
    age = int(get_number("Enter age (years): ", 10, 100))
    weight = get_number("Enter weight (kg): ", 20, 300)
    height = get_number("Enter height (cm): ", 100, 250)
    gender = get_gender()

    print("Activity Levels: 1. Sedentary | 2. Lightly active | "
          "3. Moderately active | 4. Very active | 5. Extra active")
    activity = get_choice("Choose activity level (1-5): ", 1, 5)

    print("Fitness Goals: 1. Lose Weight | 2. Maintain Weight | 3. Gain Muscle")
    goal = get_choice("Choose goal (1-3): ", 1, 3)

    bmr = calculate_bmr(weight, height, age, gender)
    tdee = calculate_tdee(bmr, activity)
    target = tdee + GOAL_ADJUSTMENT[goal]
    macros = get_macro_recommendations(target, goal)

    profile = {
        "Name": name, "Age": age, "Weight": weight, "Height": height,
        "Gender": gender, "Activity": activity, "Goal": goal,
        "BMR": round(bmr, 1), "TDEE": round(tdee, 1),
        "Target_Calories": round(target),
        "Protein_g": macros["protein"], "Carbs_g": macros["carbs"],
        "Fat_g": macros["fat"],
    }

    try:
        with open(PROFILE_FILE, "w", newline="") as f:
            writer = csv.DictWriter(f, fieldnames=PROFILE_FIELDS)
            writer.writeheader()
            writer.writerow(profile)
    except OSError:
        print("Error: could not save the profile file.")
        return

    print("\nProfile created and saved successfully!")
    print(f"BMR: {bmr:.1f} kcal | TDEE: {tdee:.1f} kcal")
    print(f"Goal: {GOAL_NAMES[goal]}")
    print(f"Your Target Daily Calories: {round(target)} kcal")
    print(f"Macros -> Protein: {macros['protein']}g, "
          f"Carbs: {macros['carbs']}g, Fat: {macros['fat']}g")


def load_profile():
    """Return the saved profile as a dictionary, or None if not found."""
    if not os.path.exists(PROFILE_FILE):
        return None
    try:
        with open(PROFILE_FILE, "r", newline="") as f:
            reader = csv.DictReader(f)
            for row in reader:
                return row
    except OSError:
        return None
    return None


# ----------------------------------------------------------------------
# Module 3 - CSV Meal Logging & Storage  (CSV append mode 'a')
# ----------------------------------------------------------------------
def create_meal_file_if_missing():
    """Create the meal CSV with a header row if it does not exist."""
    if not os.path.exists(MEAL_FILE):
        with open(MEAL_FILE, "w", newline="") as f:
            csv.writer(f).writerow(MEAL_FIELDS)


def log_meal():
    if load_profile() is None:
        print("\nPlease create a profile first (option 1).")
        return

    print("\n--- Log a Meal ---")
    meal = get_text("Enter meal name: ")
    calories = get_number("Enter calories: ", 0, 5000)
    protein = get_number("Enter protein (g): ", 0, 500)
    carbs = get_number("Enter carbs (g): ", 0, 1000)
    fat = get_number("Enter fat (g): ", 0, 500)

    create_meal_file_if_missing()
    try:
        with open(MEAL_FILE, "a", newline="") as f:
            csv.writer(f).writerow(
                [str(date.today()), meal, calories, protein, carbs, fat])
    except OSError:
        print("Error: could not save the meal.")
        return
    print(f"Successfully logged {meal}!")


# ----------------------------------------------------------------------
# Module 4 - Daily Summary & Analytics
# ----------------------------------------------------------------------
def read_todays_meals():
    """Return a list of today's meal rows (each row is a dictionary)."""
    meals = []
    if not os.path.exists(MEAL_FILE):
        return meals
    today = str(date.today())
    with open(MEAL_FILE, "r", newline="") as f:
        for row in csv.DictReader(f):
            if row["Date"] == today:
                meals.append(row)
    return meals


def progress_bar(current, target, width=20):
    """Return a text bar such as [#####---------------] 25%."""
    ratio = current / target if target > 0 else 0
    filled = min(int(ratio * width), width)
    return "[" + "#" * filled + "-" * (width - filled) + f"] {ratio * 100:.0f}%"


def view_summary():
    profile = load_profile()
    if profile is None:
        print("\nPlease create a profile first (option 1).")
        return

    meals = read_todays_meals()
    print(f"\n--- Daily Summary ({date.today()}) ---")
    if not meals:
        print("No meals logged today.")
        return

    total_cal = total_pro = total_carb = total_fat = 0.0
    print("Meals logged today:")
    for m in meals:
        cal = float(m["Calories"])
        pro = float(m["Protein"])
        total_cal += cal
        total_pro += pro
        total_carb += float(m["Carbs"])
        total_fat += float(m["Fat"])
        print(f"  - {m['Meal']}: {cal:.1f} kcal, {pro:.1f}g protein")

    t_cal = float(profile["Target_Calories"])
    t_pro = float(profile["Protein_g"])
    t_carb = float(profile["Carbs_g"])
    t_fat = float(profile["Fat_g"])

    print("\n--- Progress vs Goals ---")
    print(f"Calories : {total_cal:.1f}/{t_cal:.1f} kcal  {progress_bar(total_cal, t_cal)}")
    print(f"Protein  : {total_pro:.1f}/{t_pro:.1f} g     {progress_bar(total_pro, t_pro)}")
    print(f"Carbs    : {total_carb:.1f}/{t_carb:.1f} g     {progress_bar(total_carb, t_carb)}")
    print(f"Fat      : {total_fat:.1f}/{t_fat:.1f} g     {progress_bar(total_fat, t_fat)}")

    remaining = t_cal - total_cal
    if remaining >= 0:
        print(f"\nRemaining calories: {remaining:.1f} kcal")
    else:
        print("\nAlert: You have exceeded your daily calorie target "
              f"by {abs(remaining):.1f} kcal!")

    if total_pro < t_pro * 0.5 and total_cal > t_cal * 0.5:
        print("Tip: Your protein intake is low. Add a protein-rich food.")


# ----------------------------------------------------------------------
# Main Menu
# ----------------------------------------------------------------------
def show_menu():
    print("\n******** Personal Fitness & Macro Analyzer ********")
    print("1. Create / Update Profile")
    print("2. Log Meal")
    print("3. View Daily Summary")
    print("4. Exit")


def main():
    create_meal_file_if_missing()
    while True:
        show_menu()
        choice = input("Enter your choice (1-4): ").strip()
        if choice == "1":
            create_profile()
        elif choice == "2":
            log_meal()
        elif choice == "3":
            view_summary()
        elif choice == "4":
            print("Goodbye! Stay healthy.")
            break
        else:
            print("Invalid menu selection. Please enter 1, 2, 3 or 4.")


if __name__ == "__main__":
    main()