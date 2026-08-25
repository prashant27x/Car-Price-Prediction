"""
=============================================================================
Indian Car Ownership Cost & Tax Estimation Engine
Module: india_tax_config.py
=============================================================================
Calculates realistic estimates for:
- State-specific RTO / Road Tax (11+ Indian States)
- GST & Compensation Cess
- Comprehensive / OD + Third Party Insurance (IRDAI-style slabs)
- FASTag, Registration & Green Cess / Municipal charges
- Complete On-Road Price breakdown

DISCLAIMER:
All rates provided herein are modeled for estimation and simulation purposes.
Actual taxes and fees vary based on live state RTO circulars, vehicle dimensions,
insurance add-ons, and local authority levies.
=============================================================================
"""

TAX_DISCLAIMER = (
    "Tax, RTO, insurance, and on-road prices are estimates. "
    "Actual charges vary by state, vehicle category, insurer, and applicable government rules."
)

# Supported Indian States with standard baseline RTO percentages
STATE_RTO_CONFIG = {
    "Delhi": {
        "Petrol": {"base": 0.07, "luxury_threshold": 1000000, "luxury_rate": 0.09, "high_end": 0.10},
        "Diesel": {"base": 0.0875, "luxury_threshold": 1000000, "luxury_rate": 0.11, "high_end": 0.125},
        "CNG": {"base": 0.04, "luxury_threshold": 1000000, "luxury_rate": 0.06, "high_end": 0.08},
        "Electric": {"base": 0.00, "luxury_threshold": 1000000, "luxury_rate": 0.00, "high_end": 0.00},
        "Hybrid": {"base": 0.05, "luxury_threshold": 1000000, "luxury_rate": 0.07, "high_end": 0.08},
    },
    "Maharashtra": {
        "Petrol": {"base": 0.11, "luxury_threshold": 1000000, "luxury_rate": 0.12, "high_end": 0.13},
        "Diesel": {"base": 0.13, "luxury_threshold": 1000000, "luxury_rate": 0.14, "high_end": 0.15},
        "CNG": {"base": 0.07, "luxury_threshold": 1000000, "luxury_rate": 0.08, "high_end": 0.09},
        "Electric": {"base": 0.00, "luxury_threshold": 1000000, "luxury_rate": 0.02, "high_end": 0.04},
        "Hybrid": {"base": 0.09, "luxury_threshold": 1000000, "luxury_rate": 0.10, "high_end": 0.11},
    },
    "Karnataka": {
        "Petrol": {"base": 0.13, "luxury_threshold": 1000000, "luxury_rate": 0.14, "high_end": 0.17},
        "Diesel": {"base": 0.14, "luxury_threshold": 1000000, "luxury_rate": 0.16, "high_end": 0.18},
        "CNG": {"base": 0.10, "luxury_threshold": 1000000, "luxury_rate": 0.12, "high_end": 0.14},
        "Electric": {"base": 0.00, "luxury_threshold": 1000000, "luxury_rate": 0.00, "high_end": 0.00},
        "Hybrid": {"base": 0.11, "luxury_threshold": 1000000, "luxury_rate": 0.13, "high_end": 0.15},
    },
    "Uttar Pradesh": {
        "Petrol": {"base": 0.08, "luxury_threshold": 1000000, "luxury_rate": 0.09, "high_end": 0.10},
        "Diesel": {"base": 0.09, "luxury_threshold": 1000000, "luxury_rate": 0.10, "high_end": 0.11},
        "CNG": {"base": 0.06, "luxury_threshold": 1000000, "luxury_rate": 0.07, "high_end": 0.08},
        "Electric": {"base": 0.00, "luxury_threshold": 1000000, "luxury_rate": 0.00, "high_end": 0.00},
        "Hybrid": {"base": 0.07, "luxury_threshold": 1000000, "luxury_rate": 0.08, "high_end": 0.09},
    },
    "Haryana": {
        "Petrol": {"base": 0.05, "luxury_threshold": 600000, "luxury_rate": 0.08, "high_end": 0.10},
        "Diesel": {"base": 0.06, "luxury_threshold": 600000, "luxury_rate": 0.09, "high_end": 0.11},
        "CNG": {"base": 0.04, "luxury_threshold": 600000, "luxury_rate": 0.06, "high_end": 0.08},
        "Electric": {"base": 0.00, "luxury_threshold": 600000, "luxury_rate": 0.00, "high_end": 0.00},
        "Hybrid": {"base": 0.04, "luxury_threshold": 600000, "luxury_rate": 0.06, "high_end": 0.08},
    },
    "Rajasthan": {
        "Petrol": {"base": 0.06, "luxury_threshold": 800000, "luxury_rate": 0.08, "high_end": 0.10},
        "Diesel": {"base": 0.08, "luxury_threshold": 800000, "luxury_rate": 0.10, "high_end": 0.12},
        "CNG": {"base": 0.05, "luxury_threshold": 800000, "luxury_rate": 0.07, "high_end": 0.09},
        "Electric": {"base": 0.00, "luxury_threshold": 800000, "luxury_rate": 0.00, "high_end": 0.00},
        "Hybrid": {"base": 0.05, "luxury_threshold": 800000, "luxury_rate": 0.07, "high_end": 0.09},
    },
    "Gujarat": {
        "Petrol": {"base": 0.06, "luxury_threshold": 1000000, "luxury_rate": 0.06, "high_end": 0.07},
        "Diesel": {"base": 0.06, "luxury_threshold": 1000000, "luxury_rate": 0.06, "high_end": 0.07},
        "CNG": {"base": 0.04, "luxury_threshold": 1000000, "luxury_rate": 0.04, "high_end": 0.05},
        "Electric": {"base": 0.00, "luxury_threshold": 1000000, "luxury_rate": 0.00, "high_end": 0.00},
        "Hybrid": {"base": 0.05, "luxury_threshold": 1000000, "luxury_rate": 0.05, "high_end": 0.06},
    },
    "Punjab": {
        "Petrol": {"base": 0.07, "luxury_threshold": 1000000, "luxury_rate": 0.09, "high_end": 0.11},
        "Diesel": {"base": 0.08, "luxury_threshold": 1000000, "luxury_rate": 0.10, "high_end": 0.12},
        "CNG": {"base": 0.05, "luxury_threshold": 1000000, "luxury_rate": 0.07, "high_end": 0.09},
        "Electric": {"base": 0.00, "luxury_threshold": 1000000, "luxury_rate": 0.00, "high_end": 0.00},
        "Hybrid": {"base": 0.06, "luxury_threshold": 1000000, "luxury_rate": 0.08, "high_end": 0.10},
    },
    "Tamil Nadu": {
        "Petrol": {"base": 0.10, "luxury_threshold": 1000000, "luxury_rate": 0.12, "high_end": 0.15},
        "Diesel": {"base": 0.11, "luxury_threshold": 1000000, "luxury_rate": 0.13, "high_end": 0.16},
        "CNG": {"base": 0.08, "luxury_threshold": 1000000, "luxury_rate": 0.10, "high_end": 0.12},
        "Electric": {"base": 0.00, "luxury_threshold": 1000000, "luxury_rate": 0.00, "high_end": 0.00},
        "Hybrid": {"base": 0.09, "luxury_threshold": 1000000, "luxury_rate": 0.11, "high_end": 0.13},
    },
    "Telangana": {
        "Petrol": {"base": 0.12, "luxury_threshold": 1000000, "luxury_rate": 0.14, "high_end": 0.17},
        "Diesel": {"base": 0.13, "luxury_threshold": 1000000, "luxury_rate": 0.15, "high_end": 0.18},
        "CNG": {"base": 0.09, "luxury_threshold": 1000000, "luxury_rate": 0.11, "high_end": 0.13},
        "Electric": {"base": 0.00, "luxury_threshold": 1000000, "luxury_rate": 0.00, "high_end": 0.00},
        "Hybrid": {"base": 0.10, "luxury_threshold": 1000000, "luxury_rate": 0.12, "high_end": 0.14},
    },
    "West Bengal": {
        "Petrol": {"base": 0.055, "luxury_threshold": 1000000, "luxury_rate": 0.08, "high_end": 0.10},
        "Diesel": {"base": 0.065, "luxury_threshold": 1000000, "luxury_rate": 0.09, "high_end": 0.11},
        "CNG": {"base": 0.045, "luxury_threshold": 1000000, "luxury_rate": 0.06, "high_end": 0.08},
        "Electric": {"base": 0.00, "luxury_threshold": 1000000, "luxury_rate": 0.00, "high_end": 0.00},
        "Hybrid": {"base": 0.05, "luxury_threshold": 1000000, "luxury_rate": 0.07, "high_end": 0.09},
    },
}

DEFAULT_STATE = "Delhi"
AVAILABLE_STATES = list(STATE_RTO_CONFIG.keys())


def estimate_rto_tax(ex_showroom: float, state: str, fuel_type: str) -> float:
    """
    Computes state-level estimated Road Tax / RTO registration fee.
    """
    state_data = STATE_RTO_CONFIG.get(state, STATE_RTO_CONFIG[DEFAULT_STATE])
    fuel_data = state_data.get(fuel_type, state_data.get("Petrol"))

    if ex_showroom > 2000000:
        rate = fuel_data["high_end"]
    elif ex_showroom > fuel_data["luxury_threshold"]:
        rate = fuel_data["luxury_rate"]
    else:
        rate = fuel_data["base"]

    return round(ex_showroom * rate, 2)


def estimate_gst_and_cess(ex_showroom: float, fuel_type: str, engine_cc: float, body_type: str) -> dict:
    """
    Calculates estimated GST and Compensation Cess embedded in the ex-showroom price.
    In India:
    - EVs: 5% GST
    - Small Petrol (<1200cc, <4m): 28% GST + 1% Cess = 29%
    - Small Diesel (<1500cc, <4m): 28% GST + 3% Cess = 31%
    - Mid-size / Large Sedans: 28% GST + 15% Cess = 43%
    - SUVs (>1500cc): 28% GST + 22% Cess = 50%
    """
    if fuel_type == "Electric":
        total_tax_rate = 0.05
        gst_rate = 0.05
        cess_rate = 0.00
    elif "SUV" in body_type or engine_cc > 1500:
        total_tax_rate = 0.50
        gst_rate = 0.28
        cess_rate = 0.22
    elif "Sedan" in body_type or engine_cc > 1200:
        total_tax_rate = 0.43
        gst_rate = 0.28
        cess_rate = 0.15
    elif fuel_type == "Diesel":
        total_tax_rate = 0.31
        gst_rate = 0.28
        cess_rate = 0.03
    else:  # Small petrol/CNG hatchback
        total_tax_rate = 0.29
        gst_rate = 0.28
        cess_rate = 0.01

    # Base price before tax = Ex_Showroom / (1 + total_tax_rate)
    base_factory_price = ex_showroom / (1 + total_tax_rate)
    gst_amount = round(base_factory_price * gst_rate, 2)
    cess_amount = round(base_factory_price * cess_rate, 2)
    total_tax = round(gst_amount + cess_amount, 2)

    return {
        "base_factory_price": round(base_factory_price, 2),
        "gst_rate_percent": gst_rate * 100,
        "cess_rate_percent": cess_rate * 100,
        "total_tax_rate_percent": total_tax_rate * 100,
        "gst_amount": gst_amount,
        "cess_amount": cess_amount,
        "total_gst_cess": total_tax,
    }


def estimate_insurance(ex_showroom: float, engine_cc: float, fuel_type: str, is_new: bool = True) -> float:
    """
    Calculates estimated Comprehensive Insurance (1-Yr OD + 3-Yr Mandatory Third Party for new,
    or 1-Yr Comprehensive for used car).
    """
    # Third party IRDAI slabs
    if fuel_type == "Electric":
        tp_base = 4500
    elif engine_cc < 1000:
        tp_base = 2094
    elif engine_cc <= 1500:
        tp_base = 3416
    else:
        tp_base = 7897

    # Own Damage premium based on IDV (approx 95% of ex-showroom for new, 3.2% OD rate)
    idv = ex_showroom * (0.95 if is_new else 0.80)
    od_premium = idv * 0.031

    # Add-ons: Zero Dep, Engine protect, Roadside assistance (~15% of OD)
    addon_cost = od_premium * 0.15

    total_insurance = (od_premium + tp_base + addon_cost) * 1.18  # 18% GST on insurance
    return round(total_insurance, 2)


def estimate_other_charges(ex_showroom: float) -> dict:
    """
    FASTag, Hypothecation/Registration smart card, State Green/Municipal Cess.
    """
    fastag = 500.0
    rto_smart_card_fee = 600.0
    municipal_green_cess = 1500.0 if ex_showroom > 1000000 else 1000.0
    number_plate_hsed = 800.0
    total = fastag + rto_smart_card_fee + municipal_green_cess + number_plate_hsed
    return {
        "fastag": fastag,
        "rto_smart_card": rto_smart_card_fee,
        "green_cess": municipal_green_cess,
        "hsed_plate": number_plate_hsed,
        "total_other_charges": total,
    }


def calculate_full_on_road_price(
    ex_showroom: float,
    state: str = DEFAULT_STATE,
    fuel_type: str = "Petrol",
    engine_cc: float = 1200,
    body_type: str = "Hatchback",
) -> dict:
    """
    Generates a full breakdown of the on-road price for a new vehicle.
    """
    rto_tax = estimate_rto_tax(ex_showroom, state, fuel_type)
    gst_details = estimate_gst_and_cess(ex_showroom, fuel_type, engine_cc, body_type)
    insurance = estimate_insurance(ex_showroom, engine_cc, fuel_type, is_new=True)
    other_charges = estimate_other_charges(ex_showroom)

    total_on_road = ex_showroom + rto_tax + insurance + other_charges["total_other_charges"]

    return {
        "ex_showroom_price": round(ex_showroom, 2),
        "state": state,
        "fuel_type": fuel_type,
        "rto_tax": rto_tax,
        "gst_details": gst_details,
        "insurance": insurance,
        "other_charges": other_charges["total_other_charges"],
        "other_charges_breakdown": other_charges,
        "total_on_road_price": round(total_on_road, 2),
        "disclaimer": TAX_DISCLAIMER,
    }


def format_inr(amount: float, in_lakhs_suffix: bool = False) -> str:
    """
    Formats a numeric currency value into the standard Indian numbering format (Lakhs / Crores).
    e.g., 650000 -> "₹ 6,50,000" or "₹ 6.50 Lakhs"
    """
    if amount is None or amount < 0:
        return "₹ 0"

    if in_lakhs_suffix:
        if amount >= 10000000:
            return f"₹ {amount / 10000000:.2f} Cr"
        elif amount >= 100000:
            return f"₹ {amount / 100000:.2f} Lakhs"
        else:
            return f"₹ {amount:,.0f}"

    # Standard Indian comma notation (XX,XX,XXX)
    s = f"{int(round(amount))}"
    if len(s) <= 3:
        return f"₹ {s}"
    last_three = s[-3:]
    remaining = s[:-3]
    result = ""
    while len(remaining) > 2:
        result = "," + remaining[-2:] + result
        remaining = remaining[:-2]
    if remaining:
        result = remaining + result
    return f"₹ {result},{last_three}"
