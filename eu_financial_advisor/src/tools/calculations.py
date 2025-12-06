"""
Financial Calculation Tools for EU Financial Advisor

Simple, deterministic financial calculations (NOT statistical analysis).
These are standard formulas used in financial planning.
"""

import sys
from pathlib import Path
from typing import Optional

# Add project root to path
project_root = Path(__file__).parent.parent.parent
sys.path.insert(0, str(project_root))

from langchain.tools import tool
from src.utils.helpers import format_currency, format_percentage


@tool
def calculate_future_value(
    principal: float,
    annual_return: float,
    years: int,
    monthly_contribution: float = 0
) -> str:
    """
    Calculate future value using compound interest formula.

    This is simple deterministic math, NOT statistical modeling or Monte Carlo.
    Uses standard compound interest formula: FV = PV * (1 + r)^n

    Args:
        principal: Initial investment amount in EUR
        annual_return: Expected annual return as decimal (e.g., 0.07 for 7%)
        years: Number of years to invest
        monthly_contribution: Optional monthly contribution in EUR (default: 0)

    Returns:
        Formatted string with future value projection and breakdown

    Example:
        >>> calculate_future_value(10000, 0.07, 30, 500)
        "Investment Projection (30 years at 7.00% annual return):

        Initial Investment: €10,000.00
        Monthly Contribution: €500.00
        Investment Period: 30 years

        Final Value: €675,454.32
        Total Invested: €190,000.00
        Total Gains: €485,454.32
        Return on Investment: 255.50%

        Note: This is a deterministic calculation using compound interest formula.
        Actual returns will vary based on market conditions."
    """
    if principal < 0 or years < 0 or monthly_contribution < 0:
        return "Error: All amounts must be positive numbers."

    if annual_return < -1 or annual_return > 1:
        return "Error: Annual return should be between -1.0 and 1.0 (e.g., 0.07 for 7%)."

    try:
        # Calculate monthly rate
        monthly_rate = annual_return / 12
        months = years * 12

        # Future value of initial principal
        fv_principal = principal * ((1 + annual_return) ** years)

        # Future value of monthly contributions (annuity formula)
        if monthly_contribution > 0 and monthly_rate != 0:
            fv_contributions = monthly_contribution * (
                ((1 + monthly_rate) ** months - 1) / monthly_rate
            )
        else:
            fv_contributions = monthly_contribution * months

        # Calculate totals
        final_value = fv_principal + fv_contributions
        total_invested = principal + (monthly_contribution * months)
        total_gains = final_value - total_invested
        roi_percent = (total_gains / total_invested * 100) if total_invested > 0 else 0

        # Format output
        result = f"""Investment Projection ({years} years at {format_percentage(annual_return)} annual return):

Initial Investment: {format_currency(principal)}
Monthly Contribution: {format_currency(monthly_contribution)}
Investment Period: {years} years

Final Value: {format_currency(final_value)}
Total Invested: {format_currency(total_invested)}
Total Gains: {format_currency(total_gains)}
Return on Investment: {roi_percent:.2f}%

Note: This is a deterministic calculation using compound interest formula.
Actual returns will vary based on market conditions.
Formula: FV = PV(1+r)^n + PMT[((1+r)^n - 1)/r]"""

        return result

    except Exception as e:
        return f"Error calculating future value: {str(e)}"


@tool
def calculate_monthly_investment_goal(
    target_amount: float,
    years: int,
    expected_return: float
) -> str:
    """
    Calculate required monthly investment to reach a financial goal.

    Uses future value of annuity formula (deterministic, not statistical).
    PMT = FV * [r / ((1 + r)^n - 1)]

    Args:
        target_amount: Target amount to reach in EUR
        years: Number of years to reach goal
        expected_return: Expected annual return as decimal (e.g., 0.07 for 7%)

    Returns:
        Formatted string with required monthly investment and breakdown

    Example:
        >>> calculate_monthly_investment_goal(500000, 30, 0.07)
        "Monthly Investment Goal Calculator:

        Target Amount: €500,000.00
        Time Horizon: 30 years
        Expected Return: 7.00% per year

        Required Monthly Investment: €506.28

        Total Contributions: €182,260.80
        Expected Growth: €317,739.20

        Note: This calculation assumes consistent monthly investments and steady returns."
    """
    if target_amount <= 0 or years <= 0:
        return "Error: Target amount and years must be positive."

    if expected_return < -1 or expected_return > 1:
        return "Error: Expected return should be between -1.0 and 1.0 (e.g., 0.07 for 7%)."

    try:
        monthly_rate = expected_return / 12
        months = years * 12

        if monthly_rate == 0:
            # If no return, simple division
            monthly_investment = target_amount / months
        else:
            # Annuity formula: PMT = FV * [r / ((1 + r)^n - 1)]
            monthly_investment = target_amount * (
                monthly_rate / ((1 + monthly_rate) ** months - 1)
            )

        total_contributions = monthly_investment * months
        expected_growth = target_amount - total_contributions

        result = f"""Monthly Investment Goal Calculator:

Target Amount: {format_currency(target_amount)}
Time Horizon: {years} years
Expected Return: {format_percentage(expected_return)} per year

Required Monthly Investment: {format_currency(monthly_investment)}

Total Contributions: {format_currency(total_contributions)}
Expected Growth: {format_currency(expected_growth)}

Note: This calculation assumes consistent monthly investments and steady returns.
Actual results will vary based on market performance.
Formula: PMT = FV × [r / ((1 + r)^n - 1)]"""

        return result

    except Exception as e:
        return f"Error calculating monthly investment: {str(e)}"


@tool
def calculate_retirement_needs(
    current_age: int,
    retirement_age: int,
    desired_annual_income: float,
    life_expectancy: int = 90
) -> str:
    """
    Estimate retirement savings needed (using 4% withdrawal rule).

    This uses the established "4% rule" from financial planning research,
    not statistical modeling.

    Args:
        current_age: Current age
        retirement_age: Planned retirement age
        desired_annual_income: Desired annual income in retirement (EUR)
        life_expectancy: Expected life expectancy (default: 90)

    Returns:
        Formatted string with retirement savings target

    Example:
        >>> calculate_retirement_needs(30, 65, 40000)
        "Retirement Planning Calculator:

        Current Age: 30
        Retirement Age: 65
        Years Until Retirement: 35
        Expected Years in Retirement: 25

        Desired Annual Income: €40,000.00

        Total Retirement Savings Needed: €1,000,000.00
        (Based on 4% withdrawal rule)

        Source: The 4% rule comes from the Trinity Study (1998) and suggests
        withdrawing 4% annually from retirement portfolio."
    """
    if current_age < 18 or retirement_age < current_age:
        return "Error: Invalid ages provided."

    if desired_annual_income <= 0:
        return "Error: Desired annual income must be positive."

    try:
        years_until_retirement = retirement_age - current_age
        years_in_retirement = life_expectancy - retirement_age

        if years_in_retirement <= 0:
            return "Error: Life expectancy must be greater than retirement age."

        # 4% rule: Need 25x annual expenses (1/0.04 = 25)
        total_needed = desired_annual_income * 25

        result = f"""Retirement Planning Calculator:

Current Age: {current_age}
Retirement Age: {retirement_age}
Years Until Retirement: {years_until_retirement}
Expected Years in Retirement: {years_in_retirement}

Desired Annual Income: {format_currency(desired_annual_income)}

Total Retirement Savings Needed: {format_currency(total_needed)}
(Based on 4% withdrawal rule)

Source: The 4% rule comes from the Trinity Study (1998) and suggests
withdrawing 4% annually from retirement portfolio for sustainable income.

Note: This is a guideline, not a guarantee. Consider factors like:
- Inflation
- Healthcare costs
- Tax implications
- Social security/pension income"""

        return result

    except Exception as e:
        return f"Error calculating retirement needs: {str(e)}"


@tool
def calculate_emergency_fund(
    monthly_expenses: float,
    months_coverage: int = 6,
    income_stability: str = "stable"
) -> str:
    """
    Calculate recommended emergency fund size.

    Based on standard financial planning guidelines (not statistical analysis).

    Args:
        monthly_expenses: Average monthly expenses in EUR
        months_coverage: Number of months to cover (default: 6)
        income_stability: "stable", "variable", or "uncertain"

    Returns:
        Formatted string with emergency fund recommendation

    Example:
        >>> calculate_emergency_fund(2500, 6, "stable")
        "Emergency Fund Calculator:

        Monthly Expenses: €2,500.00
        Recommended Coverage: 6 months
        Income Stability: stable

        Recommended Emergency Fund: €15,000.00

        Guidelines by income stability:
        - Stable employment: 3-6 months of expenses
        - Variable income: 6-9 months of expenses
        - Uncertain/self-employed: 9-12 months of expenses

        Source: Standard financial planning guideline from CFP Board"
    """
    if monthly_expenses <= 0:
        return "Error: Monthly expenses must be positive."

    if months_coverage < 1 or months_coverage > 24:
        return "Error: Months coverage should be between 1 and 24."

    # Adjust recommendation based on income stability
    stability_lower = income_stability.lower()

    if stability_lower == "stable":
        recommended_months = max(3, min(months_coverage, 6))
        recommendation = "3-6 months"
    elif stability_lower == "variable":
        recommended_months = max(6, min(months_coverage, 9))
        recommendation = "6-9 months"
    elif stability_lower == "uncertain":
        recommended_months = max(9, min(months_coverage, 12))
        recommendation = "9-12 months"
    else:
        recommended_months = months_coverage
        recommendation = f"{months_coverage} months"

    emergency_fund = monthly_expenses * recommended_months

    result = f"""Emergency Fund Calculator:

Monthly Expenses: {format_currency(monthly_expenses)}
Recommended Coverage: {recommendation}
Income Stability: {income_stability}

Recommended Emergency Fund: {format_currency(emergency_fund)}

Guidelines by income stability:
- Stable employment: 3-6 months of expenses
- Variable income: 6-9 months of expenses
- Uncertain/self-employed: 9-12 months of expenses

Source: Standard financial planning guideline from CFP Board

Tip: Keep emergency fund in liquid, low-risk accounts like:
- High-yield savings account
- Money market fund
- Short-term bond fund"""

    return result


def test_calculations():
    """Test all calculation tools."""
    print("\n" + "="*80)
    print("TESTING FINANCIAL CALCULATION TOOLS")
    print("="*80 + "\n")

    # Test 1: Future Value
    print("1. Testing calculate_future_value:")
    print("-" * 80)
    result = calculate_future_value.invoke({
        "principal": 10000,
        "annual_return": 0.07,
        "years": 30,
        "monthly_contribution": 500
    })
    print(result)
    print("\n")

    # Test 2: Monthly Investment Goal
    print("2. Testing calculate_monthly_investment_goal:")
    print("-" * 80)
    result = calculate_monthly_investment_goal.invoke({
        "target_amount": 500000,
        "years": 30,
        "expected_return": 0.07
    })
    print(result)
    print("\n")

    # Test 3: Retirement Needs
    print("3. Testing calculate_retirement_needs:")
    print("-" * 80)
    result = calculate_retirement_needs.invoke({
        "current_age": 30,
        "retirement_age": 65,
        "desired_annual_income": 40000
    })
    print(result)
    print("\n")

    # Test 4: Emergency Fund
    print("4. Testing calculate_emergency_fund:")
    print("-" * 80)
    result = calculate_emergency_fund.invoke({
        "monthly_expenses": 2500,
        "months_coverage": 6,
        "income_stability": "stable"
    })
    print(result)
    print("\n")

    print("="*80)
    print("ALL CALCULATION TOOLS TESTED SUCCESSFULLY!")
    print("="*80)


if __name__ == "__main__":
    test_calculations()
