"""
=============================================================================
Auto Loan & Car EMI Calculation Engine
Module: emi_calculator.py
=============================================================================
Calculates:
- Monthly Equated Installment (EMI)
- Total Interest Payable
- Total Loan Outflow / Cost of Ownership
- Amortization summary & Interest-to-Principal ratio
- Supports standard Indian auto financing tenures (1 to 7 years)
=============================================================================
"""

from india_tax_config import format_inr


def calculate_car_loan_emi(
    principal: float,
    annual_interest_rate: float = 9.5,
    tenure_months: int = 60,
    down_payment: float = 0.0
) -> dict:
    """
    Computes auto loan EMI and amortization totals.

    Parameters:
    - principal: Vehicle price or total requested loan amount (₹)
    - annual_interest_rate: Annual percentage rate (e.g. 8.75% - 11.5%)
    - tenure_months: Duration in months (12, 24, 36, 48, 60, 72, 84)
    - down_payment: Upfront down payment paid by buyer
    """
    effective_loan_amount = max(0.0, principal - down_payment)

    if effective_loan_amount <= 0 or tenure_months <= 0:
        return {
            "loan_amount": 0.0,
            "down_payment": down_payment,
            "annual_interest_rate": annual_interest_rate,
            "tenure_months": tenure_months,
            "monthly_emi": 0.0,
            "total_interest": 0.0,
            "total_payment": 0.0,
            "principal_pct": 100.0,
            "interest_pct": 0.0,
            "formatted": {
                "loan_amount": format_inr(0),
                "monthly_emi": format_inr(0),
                "total_interest": format_inr(0),
                "total_payment": format_inr(0),
            }
        }

    if annual_interest_rate <= 0.001:
        # Zero interest promotion
        monthly_emi = effective_loan_amount / tenure_months
        total_interest = 0.0
        total_payment = effective_loan_amount
    else:
        monthly_r = (annual_interest_rate / 12.0) / 100.0
        # Standard EMI = P * r * (1+r)^n / ((1+r)^n - 1)
        factor = (1.0 + monthly_r) ** tenure_months
        monthly_emi = (effective_loan_amount * monthly_r * factor) / (factor - 1.0)
        total_payment = monthly_emi * tenure_months
        total_interest = total_payment - effective_loan_amount

    principal_pct = (effective_loan_amount / total_payment) * 100.0 if total_payment > 0 else 100.0
    interest_pct = 100.0 - principal_pct

    # Yearly Amortization Overview
    yearly_schedule = []
    balance = effective_loan_amount
    monthly_r = (annual_interest_rate / 12.0) / 100.0 if annual_interest_rate > 0 else 0

    for yr in range(1, (tenure_months // 12) + (1 if tenure_months % 12 != 0 else 0) + 1):
        months_in_yr = min(12, tenure_months - (yr - 1) * 12)
        if months_in_yr <= 0:
            break
        yr_interest = 0.0
        yr_principal = 0.0
        for _ in range(months_in_yr):
            intr = balance * monthly_r
            prn = monthly_emi - intr
            balance = max(0.0, balance - prn)
            yr_interest += intr
            yr_principal += prn

        yearly_schedule.append({
            "year": yr,
            "principal_paid": round(yr_principal, 2),
            "interest_paid": round(yr_interest, 2),
            "closing_balance": round(balance, 2)
        })

    return {
        "loan_amount": round(effective_loan_amount, 2),
        "down_payment": round(down_payment, 2),
        "annual_interest_rate": annual_interest_rate,
        "tenure_months": tenure_months,
        "tenure_years": round(tenure_months / 12.0, 1),
        "monthly_emi": round(monthly_emi, 2),
        "total_interest": round(total_interest, 2),
        "total_payment": round(total_payment, 2),
        "principal_pct": round(principal_pct, 1),
        "interest_pct": round(interest_pct, 1),
        "yearly_schedule": yearly_schedule,
        "formatted": {
            "loan_amount": format_inr(effective_loan_amount),
            "monthly_emi": format_inr(monthly_emi),
            "total_interest": format_inr(total_interest),
            "total_payment": format_inr(total_payment),
            "down_payment": format_inr(down_payment)
        }
    }
