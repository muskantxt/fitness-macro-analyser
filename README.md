# Personal Fitness & Macro Analyzer

A command-line Python app that turns your food logs into clear, goal-aware daily insights.

Made for **Computational Thinking and Programming (2026CSAE100)** at Bennett University.

## What it does

- Takes your profile (age, weight, height, gender, activity level, goal)
- Calculates your BMR, TDEE and daily calorie target using the Mifflin-St Jeor equation
- Splits your calories into protein, carbs and fat targets based on your goal
- Saves every meal you log in a CSV file
- Shows a daily summary with progress bars, calories remaining and alerts

## How it works

1. **Input** - set up your profile and goal
2. **Calculate** - BMR, TDEE and macros
3. **Record** - log meals into a CSV
4. **Review** - see your progress and tips

## Modules

| Module | Description | Built by |
|---|---|---|
| 1 | Biometric Profile Setup | Anushka |
| 2 | Macro Allocator Engine | Anushka |
| 3 | CSV Meal Logging & Storage | Riddhish, Muskan |
| 4 | Daily Summary & Analytics | Johan |
| 5 | Input Validator & Handler | Muskan, Johan |

## How to run

You only need Python 3. No extra libraries, it uses just the standard library (`csv`, `os`, `datetime`).

```
python main.py
```

Then use the menu:

1. Create / Update Profile
2. Log Meal
3. View Daily Summary
4. Exit

## Concepts used

Functions, loops, conditions, dictionaries, CSV file handling, input validation and exception handling.

## Team

Anushka, Riddhish, Muskan and Johan

**Log, analyze, improve.**