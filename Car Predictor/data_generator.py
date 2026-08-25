"""
=============================================================================
Indian Automobile Market Dataset Generator
Module: data_generator.py
=============================================================================
Generates a realistic, highly correlated dataset of Indian used cars (2,500+ records)
reflecting realistic market dynamics:
- Brand brand equity & residual value curves (Toyota/Maruti retention vs Luxury depreciation)
- Engine CC, Horsepower, Fuel, Transmission, Mileage tradeoffs
- Mileage-based depreciation and vehicle age decay curves
- Ownership, Service history, Accident history, Safety ratings
- Configurable noise simulating authentic market variance

Saves clean CSV to: data/indian_cars.csv
=============================================================================
"""

import os
import random
import numpy as np
import pandas as pd

CURRENT_YEAR = 2026

# Brand Catalog with model specs, typical engine cc range, power, mileage, segment & baseline price (₹ Lakhs)
BRAND_MODEL_CATALOG = {
    "Maruti Suzuki": {
        "Swift": {"body": "Hatchback", "cc": (1197, 1197), "bhp": (88, 90), "kmpl": (22.0, 24.5), "base_lakhs": 6.0, "top_lakhs": 9.0, "fuels": ["Petrol", "CNG"], "safety": (2, 3), "seats": 5},
        "Baleno": {"body": "Hatchback", "cc": (1197, 1197), "bhp": (88, 90), "kmpl": (21.5, 23.8), "base_lakhs": 6.7, "top_lakhs": 9.9, "fuels": ["Petrol", "CNG"], "safety": (3, 4), "seats": 5},
        "Wagon R": {"body": "Hatchback", "cc": (998, 1197), "bhp": (67, 88), "kmpl": (23.5, 25.1), "base_lakhs": 5.5, "top_lakhs": 7.4, "fuels": ["Petrol", "CNG"], "safety": (1, 2), "seats": 5},
        "Alto": {"body": "Hatchback", "cc": (796, 998), "bhp": (47, 66), "kmpl": (24.0, 26.0), "base_lakhs": 3.9, "top_lakhs": 5.8, "fuels": ["Petrol", "CNG"], "safety": (1, 2), "seats": 4},
        "Dzire": {"body": "Sedan", "cc": (1197, 1197), "bhp": (88, 90), "kmpl": (22.4, 24.1), "base_lakhs": 6.6, "top_lakhs": 9.4, "fuels": ["Petrol", "CNG"], "safety": (3, 5), "seats": 5},
        "Brezza": {"body": "Compact SUV", "cc": (1462, 1462), "bhp": (102, 103), "kmpl": (17.5, 19.8), "base_lakhs": 8.4, "top_lakhs": 14.1, "fuels": ["Petrol", "CNG"], "safety": (4, 4), "seats": 5},
        "Ertiga": {"body": "MUV", "cc": (1462, 1462), "bhp": (102, 103), "kmpl": (18.0, 20.5), "base_lakhs": 8.7, "top_lakhs": 13.2, "fuels": ["Petrol", "CNG"], "safety": (3, 3), "seats": 7},
        "Grand Vitara": {"body": "SUV", "cc": (1462, 1490), "bhp": (102, 114), "kmpl": (19.0, 27.9), "base_lakhs": 10.8, "top_lakhs": 19.9, "fuels": ["Petrol", "Hybrid", "CNG"], "safety": (4, 5), "seats": 5},
    },
    "Hyundai": {
        "Creta": {"body": "SUV", "cc": (1493, 1497), "bhp": (113, 158), "kmpl": (16.8, 21.4), "base_lakhs": 11.0, "top_lakhs": 20.1, "fuels": ["Petrol", "Diesel"], "safety": (3, 4), "seats": 5},
        "Venue": {"body": "Compact SUV", "cc": (998, 1493), "bhp": (82, 118), "kmpl": (17.5, 22.7), "base_lakhs": 7.9, "top_lakhs": 13.5, "fuels": ["Petrol", "Diesel"], "safety": (3, 4), "seats": 5},
        "i20": {"body": "Hatchback", "cc": (998, 1197), "bhp": (82, 118), "kmpl": (18.0, 20.3), "base_lakhs": 7.0, "top_lakhs": 11.2, "fuels": ["Petrol"], "safety": (3, 4), "seats": 5},
        "Verna": {"body": "Sedan", "cc": (1482, 1497), "bhp": (113, 158), "kmpl": (17.4, 20.6), "base_lakhs": 11.0, "top_lakhs": 17.4, "fuels": ["Petrol"], "safety": (5, 5), "seats": 5},
        "Grand i10 Nios": {"body": "Hatchback", "cc": (1197, 1197), "bhp": (82, 83), "kmpl": (20.0, 21.0), "base_lakhs": 5.9, "top_lakhs": 8.5, "fuels": ["Petrol", "CNG"], "safety": (2, 3), "seats": 5},
        "Alcazar": {"body": "SUV", "cc": (1482, 1493), "bhp": (113, 158), "kmpl": (16.0, 20.4), "base_lakhs": 16.8, "top_lakhs": 21.5, "fuels": ["Petrol", "Diesel"], "safety": (4, 4), "seats": 7},
    },
    "Tata": {
        "Nexon": {"body": "Compact SUV", "cc": (1199, 1497), "bhp": (113, 120), "kmpl": (17.0, 24.1), "base_lakhs": 8.1, "top_lakhs": 15.6, "fuels": ["Petrol", "Diesel", "Electric"], "safety": (5, 5), "seats": 5},
        "Punch": {"body": "Compact SUV", "cc": (1199, 1199), "bhp": (86, 88), "kmpl": (18.8, 20.1), "base_lakhs": 6.1, "top_lakhs": 10.2, "fuels": ["Petrol", "CNG", "Electric"], "safety": (5, 5), "seats": 5},
        "Harrier": {"body": "SUV", "cc": (1956, 1956), "bhp": (168, 170), "kmpl": (14.6, 16.8), "base_lakhs": 15.5, "top_lakhs": 26.4, "fuels": ["Diesel"], "safety": (5, 5), "seats": 5},
        "Safari": {"body": "SUV", "cc": (1956, 1956), "bhp": (168, 170), "kmpl": (14.5, 16.3), "base_lakhs": 16.2, "top_lakhs": 27.3, "fuels": ["Diesel"], "safety": (5, 5), "seats": 7},
        "Altroz": {"body": "Hatchback", "cc": (1199, 1497), "bhp": (86, 108), "kmpl": (18.5, 23.6), "base_lakhs": 6.6, "top_lakhs": 10.8, "fuels": ["Petrol", "Diesel", "CNG"], "safety": (5, 5), "seats": 5},
        "Tiago": {"body": "Hatchback", "cc": (1199, 1199), "bhp": (72, 85), "kmpl": (19.0, 20.0), "base_lakhs": 5.6, "top_lakhs": 8.2, "fuels": ["Petrol", "CNG", "Electric"], "safety": (4, 4), "seats": 5},
    },
    "Mahindra": {
        "XUV700": {"body": "SUV", "cc": (1997, 2184), "bhp": (153, 197), "kmpl": (13.0, 16.6), "base_lakhs": 14.0, "top_lakhs": 26.9, "fuels": ["Petrol", "Diesel"], "safety": (5, 5), "seats": 7},
        "Thar": {"body": "SUV", "cc": (1497, 2184), "bhp": (117, 150), "kmpl": (12.5, 15.2), "base_lakhs": 11.3, "top_lakhs": 17.6, "fuels": ["Petrol", "Diesel"], "safety": (4, 4), "seats": 4},
        "Scorpio-N": {"body": "SUV", "cc": (1997, 2184), "bhp": (130, 200), "kmpl": (13.5, 16.2), "base_lakhs": 13.6, "top_lakhs": 24.5, "fuels": ["Petrol", "Diesel"], "safety": (5, 5), "seats": 7},
        "XUV300": {"body": "Compact SUV", "cc": (1197, 1497), "bhp": (108, 129), "kmpl": (16.5, 20.1), "base_lakhs": 7.9, "top_lakhs": 14.7, "fuels": ["Petrol", "Diesel"], "safety": (5, 5), "seats": 5},
        "Bolero": {"body": "MUV", "cc": (1493, 1493), "bhp": (75, 75), "kmpl": (14.0, 16.0), "base_lakhs": 9.8, "top_lakhs": 10.9, "fuels": ["Diesel"], "safety": (2, 3), "seats": 7},
    },
    "Toyota": {
        "Fortuner": {"body": "SUV", "cc": (2694, 2755), "bhp": (164, 201), "kmpl": (10.0, 14.2), "base_lakhs": 33.4, "top_lakhs": 51.4, "fuels": ["Petrol", "Diesel"], "safety": (5, 5), "seats": 7},
        "Innova Crysta": {"body": "MUV", "cc": (2393, 2393), "bhp": (148, 150), "kmpl": (12.0, 15.1), "base_lakhs": 19.9, "top_lakhs": 26.5, "fuels": ["Diesel"], "safety": (5, 5), "seats": 7},
        "Urban Cruiser Hyryder": {"body": "SUV", "cc": (1462, 1490), "bhp": (102, 114), "kmpl": (19.4, 27.9), "base_lakhs": 11.1, "top_lakhs": 20.2, "fuels": ["Petrol", "Hybrid", "CNG"], "safety": (4, 5), "seats": 5},
        "Glanza": {"body": "Hatchback", "cc": (1197, 1197), "bhp": (88, 89), "kmpl": (22.3, 23.8), "base_lakhs": 6.8, "top_lakhs": 10.0, "fuels": ["Petrol", "CNG"], "safety": (3, 4), "seats": 5},
        "Camry": {"body": "Luxury Sedan", "cc": (2487, 2487), "bhp": (215, 218), "kmpl": (19.1, 19.3), "base_lakhs": 46.2, "top_lakhs": 46.2, "fuels": ["Hybrid"], "safety": (5, 5), "seats": 5},
    },
    "Honda": {
        "City": {"body": "Sedan", "cc": (1498, 1498), "bhp": (119, 124), "kmpl": (17.8, 27.1), "base_lakhs": 11.8, "top_lakhs": 16.5, "fuels": ["Petrol", "Hybrid"], "safety": (4, 5), "seats": 5},
        "Amaze": {"body": "Sedan", "cc": (1199, 1199), "bhp": (89, 90), "kmpl": (18.3, 18.6), "base_lakhs": 7.2, "top_lakhs": 9.9, "fuels": ["Petrol"], "safety": (4, 4), "seats": 5},
        "Elevate": {"body": "SUV", "cc": (1498, 1498), "bhp": (119, 121), "kmpl": (15.3, 16.9), "base_lakhs": 11.7, "top_lakhs": 16.4, "fuels": ["Petrol"], "safety": (4, 5), "seats": 5},
    },
    "Kia": {
        "Seltos": {"body": "SUV", "cc": (1493, 1497), "bhp": (113, 158), "kmpl": (17.0, 20.7), "base_lakhs": 10.9, "top_lakhs": 20.3, "fuels": ["Petrol", "Diesel"], "safety": (3, 4), "seats": 5},
        "Sonet": {"body": "Compact SUV", "cc": (998, 1493), "bhp": (82, 118), "kmpl": (18.2, 24.1), "base_lakhs": 7.9, "top_lakhs": 15.7, "fuels": ["Petrol", "Diesel"], "safety": (3, 4), "seats": 5},
        "Carens": {"body": "MUV", "cc": (1493, 1497), "bhp": (113, 158), "kmpl": (15.7, 21.3), "base_lakhs": 10.5, "top_lakhs": 19.6, "fuels": ["Petrol", "Diesel"], "safety": (3, 4), "seats": 7},
    },
    "Volkswagen": {
        "Virtus": {"body": "Sedan", "cc": (999, 1498), "bhp": (114, 148), "kmpl": (18.1, 20.8), "base_lakhs": 11.5, "top_lakhs": 19.4, "fuels": ["Petrol"], "safety": (5, 5), "seats": 5},
        "Taigun": {"body": "SUV", "cc": (999, 1498), "bhp": (114, 148), "kmpl": (17.2, 19.8), "base_lakhs": 11.7, "top_lakhs": 19.9, "fuels": ["Petrol"], "safety": (5, 5), "seats": 5},
        "Polo": {"body": "Hatchback", "cc": (999, 1198), "bhp": (75, 108), "kmpl": (17.0, 18.2), "base_lakhs": 6.2, "top_lakhs": 10.2, "fuels": ["Petrol", "Diesel"], "safety": (4, 4), "seats": 5},
    },
    "Skoda": {
        "Slavia": {"body": "Sedan", "cc": (999, 1498), "bhp": (114, 148), "kmpl": (18.7, 20.3), "base_lakhs": 11.6, "top_lakhs": 19.1, "fuels": ["Petrol"], "safety": (5, 5), "seats": 5},
        "Kushaq": {"body": "SUV", "cc": (999, 1498), "bhp": (114, 148), "kmpl": (17.8, 19.7), "base_lakhs": 11.9, "top_lakhs": 20.4, "fuels": ["Petrol"], "safety": (5, 5), "seats": 5},
        "Octavia": {"body": "Luxury Sedan", "cc": (1984, 1984), "bhp": (187, 190), "kmpl": (15.8, 16.0), "base_lakhs": 27.3, "top_lakhs": 30.4, "fuels": ["Petrol"], "safety": (5, 5), "seats": 5},
    },
    "MG": {
        "Hector": {"body": "SUV", "cc": (1451, 1956), "bhp": (141, 168), "kmpl": (13.7, 15.5), "base_lakhs": 14.0, "top_lakhs": 22.1, "fuels": ["Petrol", "Diesel"], "safety": (4, 4), "seats": 5},
        "Astor": {"body": "Compact SUV", "cc": (1349, 1498), "bhp": (108, 138), "kmpl": (14.0, 15.4), "base_lakhs": 9.9, "top_lakhs": 18.2, "fuels": ["Petrol"], "safety": (4, 4), "seats": 5},
        "ZS EV": {"body": "SUV", "cc": (0, 0), "bhp": (174, 174), "kmpl": (0, 0), "base_lakhs": 18.9, "top_lakhs": 25.4, "fuels": ["Electric"], "safety": (5, 5), "seats": 5},
    },
    "Renault": {
        "Kwid": {"body": "Hatchback", "cc": (999, 999), "bhp": (67, 68), "kmpl": (21.7, 22.3), "base_lakhs": 4.7, "top_lakhs": 6.4, "fuels": ["Petrol"], "safety": (2, 2), "seats": 5},
        "Triber": {"body": "MUV", "cc": (999, 999), "bhp": (71, 72), "kmpl": (18.2, 19.0), "base_lakhs": 6.0, "top_lakhs": 8.9, "fuels": ["Petrol"], "safety": (4, 4), "seats": 7},
        "Kiger": {"body": "Compact SUV", "cc": (999, 999), "bhp": (71, 99), "kmpl": (18.2, 20.6), "base_lakhs": 6.0, "top_lakhs": 11.2, "fuels": ["Petrol"], "safety": (4, 4), "seats": 5},
    },
    "Nissan": {
        "Magnite": {"body": "Compact SUV", "cc": (999, 999), "bhp": (71, 99), "kmpl": (17.4, 20.0), "base_lakhs": 6.0, "top_lakhs": 11.1, "fuels": ["Petrol"], "safety": (4, 4), "seats": 5},
    },
    "Jeep": {
        "Compass": {"body": "SUV", "cc": (1956, 1956), "bhp": (168, 170), "kmpl": (15.3, 17.1), "base_lakhs": 20.5, "top_lakhs": 32.5, "fuels": ["Diesel"], "safety": (5, 5), "seats": 5},
        "Meridian": {"body": "SUV", "cc": (1956, 1956), "bhp": (168, 170), "kmpl": (15.0, 16.2), "base_lakhs": 33.7, "top_lakhs": 39.8, "fuels": ["Diesel"], "safety": (5, 5), "seats": 7},
    },
    "BMW": {
        "3 Series": {"body": "Luxury Sedan", "cc": (1998, 2998), "bhp": (255, 382), "kmpl": (13.0, 16.1), "base_lakhs": 60.5, "top_lakhs": 72.9, "fuels": ["Petrol"], "safety": (5, 5), "seats": 5},
        "X1": {"body": "Luxury SUV", "cc": (1499, 1995), "bhp": (134, 148), "kmpl": (16.3, 20.3), "base_lakhs": 49.5, "top_lakhs": 52.5, "fuels": ["Petrol", "Diesel"], "safety": (5, 5), "seats": 5},
        "5 Series": {"body": "Luxury Sedan", "cc": (1995, 1998), "bhp": (248, 252), "kmpl": (14.8, 17.4), "base_lakhs": 68.9, "top_lakhs": 77.5, "fuels": ["Petrol", "Diesel"], "safety": (5, 5), "seats": 5},
    },
    "Mercedes-Benz": {
        "C-Class": {"body": "Luxury Sedan", "cc": (1496, 1993), "bhp": (201, 261), "kmpl": (16.9, 23.0), "base_lakhs": 61.8, "top_lakhs": 69.0, "fuels": ["Petrol", "Diesel"], "safety": (5, 5), "seats": 5},
        "GLC": {"body": "Luxury SUV", "cc": (1993, 1999), "bhp": (194, 255), "kmpl": (14.7, 19.4), "base_lakhs": 75.9, "top_lakhs": 76.9, "fuels": ["Petrol", "Diesel"], "safety": (5, 5), "seats": 5},
        "E-Class": {"body": "Luxury Sedan", "cc": (1991, 2925), "bhp": (194, 282), "kmpl": (15.0, 16.1), "base_lakhs": 76.0, "top_lakhs": 89.0, "fuels": ["Petrol", "Diesel"], "safety": (5, 5), "seats": 5},
    },
    "Audi": {
        "A4": {"body": "Luxury Sedan", "cc": (1984, 1984), "bhp": (201, 204), "kmpl": (17.4, 17.4), "base_lakhs": 46.0, "top_lakhs": 54.5, "fuels": ["Petrol"], "safety": (5, 5), "seats": 5},
        "Q3": {"body": "Luxury SUV", "cc": (1984, 1984), "bhp": (187, 190), "kmpl": (14.9, 15.0), "base_lakhs": 44.2, "top_lakhs": 53.7, "fuels": ["Petrol"], "safety": (5, 5), "seats": 5},
        "A6": {"body": "Luxury Sedan", "cc": (1984, 1984), "bhp": (241, 245), "kmpl": (14.0, 14.1), "base_lakhs": 64.4, "top_lakhs": 70.8, "fuels": ["Petrol"], "safety": (5, 5), "seats": 5},
    }
}

STATES = [
    "Delhi", "Maharashtra", "Karnataka", "Uttar Pradesh",
    "Haryana", "Rajasthan", "Gujarat", "Punjab",
    "Tamil Nadu", "Telangana", "West Bengal"
]

VARIANTS = ["Base", "Mid", "Top", "Luxury"]
SERVICE_HISTORIES = ["Authorized Dealer", "Partial Authorized", "Local Garage", "None"]
ACCIDENT_HISTORIES = ["None", "Minor Scratches/Dents", "Major Accident"]
SUNROOFS = ["None", "Standard", "Panoramic"]

# Brand market value retention multipliers
BRAND_RESALE_WEIGHTS = {
    "Toyota": 1.08,
    "Maruti Suzuki": 1.06,
    "Honda": 1.02,
    "Hyundai": 1.00,
    "Kia": 0.99,
    "Tata": 0.98,
    "Mahindra": 0.98,
    "Volkswagen": 0.93,
    "Skoda": 0.91,
    "MG": 0.90,
    "Renault": 0.88,
    "Nissan": 0.87,
    "Jeep": 0.89,
    "BMW": 0.83,
    "Mercedes-Benz": 0.84,
    "Audi": 0.82,
}


def generate_single_car(brand: str, model: str, year: int) -> dict:
    """
    Generates a single consistent record for a car.
    """
    model_info = BRAND_MODEL_CATALOG[brand][model]
    age = CURRENT_YEAR - year

    fuel = random.choice(model_info["fuels"])
    variant = random.choices(VARIANTS, weights=[0.25, 0.40, 0.25, 0.10])[0]

    # Transmission logic
    if brand in ["BMW", "Mercedes-Benz", "Audi"] or fuel == "Electric":
        transmission = "Automatic"
    else:
        transmission = random.choices(["Manual", "Automatic"], weights=[0.60, 0.40])[0]

    # Engine CC & Power
    c1, c2 = model_info["cc"]
    min_cc, max_cc = min(c1, c2), max(c1, c2)
    engine_cc = random.randint(min_cc, max_cc) if min_cc > 0 else 0

    b1, b2 = model_info["bhp"]
    min_bhp, max_bhp = min(b1, b2), max(b1, b2)
    power_bhp = round(random.uniform(min_bhp, max_bhp), 1)

    # Mileage (kmpl)
    k1, k2 = model_info["kmpl"]
    min_kmpl, max_kmpl = min(k1, k2), max(k1, k2)
    if fuel == "Electric":
        mileage = 0.0
    else:
        mileage = round(random.uniform(min_kmpl, max_kmpl) + (-1.2 if transmission == "Automatic" else 0.5), 1)

    # Ex-showroom price estimation based on variant
    base_p = model_info["base_lakhs"] * 100000
    top_p = model_info["top_lakhs"] * 100000
    var_mult = {"Base": 0.0, "Mid": 0.35, "Top": 0.75, "Luxury": 1.0}[variant]
    ex_showroom = round(base_p + (top_p - base_p) * var_mult + random.uniform(-15000, 25000), -3)

    # Kilometers Driven based on age
    avg_yearly_km = random.uniform(8000, 16000)
    km_driven = int(round(age * avg_yearly_km + random.uniform(2000, 12000), -2))
    km_driven = max(1000, min(km_driven, 260000))

    # Owners count
    if age <= 2:
        owners = 1
    elif age <= 5:
        owners = random.choices([1, 2, 3], weights=[0.75, 0.22, 0.03])[0]
    elif age <= 8:
        owners = random.choices([1, 2, 3, 4], weights=[0.45, 0.40, 0.12, 0.03])[0]
    else:
        owners = random.choices([1, 2, 3, 4], weights=[0.25, 0.45, 0.22, 0.08])[0]

    # Service & Accident history
    service = random.choices(
        SERVICE_HISTORIES,
        weights=[0.55 if age < 5 else 0.35, 0.25, 0.15, 0.05 if age < 5 else 0.15]
    )[0]

    accident = random.choices(
        ACCIDENT_HISTORIES,
        weights=[0.78, 0.18, 0.04]
    )[0]

    # Safety & Features
    min_safe, max_safe = model_info["safety"]
    safety_rating = random.randint(min_safe, max_safe)

    if brand in ["BMW", "Mercedes-Benz", "Audi"]:
        airbags = random.choice([6, 7, 8, 9, 10])
        sunroof = random.choice(["Standard", "Panoramic"])
    else:
        airbags = 2 if variant == "Base" else (6 if variant in ["Top", "Luxury"] else random.choice([2, 4, 6]))
        if variant in ["Top", "Luxury"] and model_info["body"] in ["SUV", "Sedan", "Compact SUV"]:
            sunroof = random.choice(["Standard", "Panoramic"])
        else:
            sunroof = "None"

    state = random.choice(STATES)

    # -------------------------------------------------------------
    # REALISTIC DEPRECIATION & PRICING FORMULA
    # -------------------------------------------------------------
    # 1. Base depreciation curve by age
    if age == 0:
        age_deprec = 0.08
    elif age == 1:
        age_deprec = 0.16
    elif age == 2:
        age_deprec = 0.25
    elif age == 3:
        age_deprec = 0.34
    elif age == 4:
        age_deprec = 0.42
    elif age == 5:
        age_deprec = 0.50
    elif age == 6:
        age_deprec = 0.57
    elif age == 7:
        age_deprec = 0.63
    elif age == 8:
        age_deprec = 0.69
    elif age == 9:
        age_deprec = 0.74
    elif age == 10:
        age_deprec = 0.79
    else:
        age_deprec = min(0.88, 0.79 + (age - 10) * 0.025)

    # Luxury cars lose value significantly faster after 5 years (costly maintenance)
    if brand in ["BMW", "Mercedes-Benz", "Audi"] and age >= 3:
        age_deprec = min(0.89, age_deprec * 1.15)

    residual_ratio = 1.0 - age_deprec

    # 2. Brand resale multiplier
    brand_mult = BRAND_RESALE_WEIGHTS.get(brand, 1.0)
    residual_ratio *= brand_mult

    # 3. KM Driven adjustment (vs nominal expected km = age * 12,000)
    nominal_km = max(8000, age * 12000)
    km_diff = km_driven - nominal_km
    # +/- 1.5% per 15,000 km deviation
    km_factor = 1.0 - (km_diff / 15000.0) * 0.018
    residual_ratio *= max(0.70, min(1.15, km_factor))

    # 4. Owners penalty
    owner_mult = {1: 1.00, 2: 0.91, 3: 0.82, 4: 0.73}[owners]
    residual_ratio *= owner_mult

    # 5. Service history effect
    service_mult = {
        "Authorized Dealer": 1.05,
        "Partial Authorized": 1.00,
        "Local Garage": 0.94,
        "None": 0.86
    }[service]
    residual_ratio *= service_mult

    # 6. Accident history impact
    accident_mult = {
        "None": 1.02,
        "Minor Scratches/Dents": 0.92,
        "Major Accident": 0.68
    }[accident]
    residual_ratio *= accident_mult

    # 7. Features & safety bonus
    feature_bonus = 1.0
    if transmission == "Automatic":
        feature_bonus += 0.025
    if safety_rating == 5:
        feature_bonus += 0.02
    if sunroof == "Panoramic":
        feature_bonus += 0.02
    residual_ratio *= feature_bonus

    # 8. Add controlled market noise (~ 3.5% std dev)
    market_noise = random.gauss(1.0, 0.035)
    residual_ratio *= market_noise

    # Floor price to at least 8% of original or min 50k
    residual_ratio = max(0.08, residual_ratio)
    predicted_selling_price = round(ex_showroom * residual_ratio, -3)
    predicted_selling_price = max(45000, predicted_selling_price)

    return {
        "Brand": brand,
        "Model": model,
        "Year": year,
        "Age": age,
        "Selling_Price": int(predicted_selling_price),
        "Ex_Showroom_Price": int(ex_showroom),
        "Kilometers_Driven": km_driven,
        "Fuel_Type": fuel,
        "Transmission": transmission,
        "Owners": owners,
        "Mileage_kmpl": mileage,
        "Engine_CC": engine_cc,
        "Power_BHP": power_bhp,
        "Seating_Capacity": model_info["seats"],
        "Body_Type": model_info["body"],
        "Variant": variant,
        "Service_History": service,
        "Accident_History": accident,
        "Safety_Rating": safety_rating,
        "Airbags": airbags,
        "Sunroof": sunroof,
        "State": state
    }


def generate_dataset(num_samples: int = 2600, output_path: str = "data/indian_cars.csv") -> pd.DataFrame:
    """
    Generates realistic Indian used car records and writes to CSV.
    """
    random.seed(42)
    np.random.seed(42)

    data = []
    brands = list(BRAND_MODEL_CATALOG.keys())
    # Brand probability weights in Indian market (higher volume for Maruti, Hyundai, Tata, etc.)
    brand_weights = [
        0.20,  # Maruti Suzuki
        0.16,  # Hyundai
        0.14,  # Tata
        0.12,  # Mahindra
        0.08,  # Toyota
        0.06,  # Honda
        0.06,  # Kia
        0.03,  # Volkswagen
        0.03,  # Skoda
        0.03,  # MG
        0.02,  # Renault
        0.015, # Nissan
        0.015, # Jeep
        0.015, # BMW
        0.015, # Mercedes-Benz
        0.01,  # Audi
    ]

    for _ in range(num_samples):
        brand = random.choices(brands, weights=brand_weights)[0]
        models = list(BRAND_MODEL_CATALOG[brand].keys())
        model = random.choice(models)

        # Manufacturing year distribution (skewed towards 2014-2024)
        years = list(range(2010, CURRENT_YEAR + 1))
        year_weights = [
            0.02, 0.03, 0.04, 0.05, 0.07, 0.08, 0.09, 0.10,
            0.11, 0.11, 0.10, 0.08, 0.06, 0.04, 0.02, 0.01, 0.005
        ][:len(years)]
        # Normalize weights
        s = sum(year_weights)
        year_weights = [w / s for w in year_weights]
        year = random.choices(years, weights=year_weights)[0]

        car = generate_single_car(brand, model, year)
        data.append(car)

    df = pd.DataFrame(data)

    # Ensure output directory exists
    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    df.to_csv(output_path, index=False)
    print(f"[+] Successfully generated {len(df):,} realistic Indian car records at: {output_path}")
    return df


if __name__ == "__main__":
    generate_dataset()
