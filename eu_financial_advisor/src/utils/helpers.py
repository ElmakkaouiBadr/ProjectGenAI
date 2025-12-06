"""
Helper utilities for EU Financial Advisor

General-purpose utility functions used across the project.
"""

import sys
from pathlib import Path
from typing import Dict, List, Any, Optional
import json
from datetime import datetime

# Add project root to path
project_root = Path(__file__).parent.parent.parent
sys.path.insert(0, str(project_root))


def format_currency(amount: float, currency: str = "EUR") -> str:
    """
    Format a number as currency.

    Args:
        amount: Numeric amount
        currency: Currency code (default: EUR)

    Returns:
        Formatted currency string (e.g., "€1,234.56")
    """
    if currency == "EUR":
        symbol = "€"
    elif currency == "USD":
        symbol = "$"
    elif currency == "GBP":
        symbol = "£"
    else:
        symbol = currency + " "

    return f"{symbol}{amount:,.2f}"


def format_percentage(value: float, decimals: int = 2) -> str:
    """
    Format a number as percentage.

    Args:
        value: Value as decimal (e.g., 0.065 for 6.5%)
        decimals: Number of decimal places

    Returns:
        Formatted percentage string (e.g., "6.50%")
    """
    return f"{value * 100:.{decimals}f}%"


def calculate_compound_interest(
    principal: float,
    annual_rate: float,
    years: int,
    monthly_contribution: float = 0
) -> Dict[str, float]:
    """
    Calculate compound interest with optional monthly contributions.

    This is a simple financial calculation, NOT statistical analysis.

    Formula:
    - For lump sum: FV = PV * (1 + r)^n
    - For annuity: FV = PMT * [((1 + r)^n - 1) / r]

    Args:
        principal: Initial investment amount
        annual_rate: Annual rate of return (as decimal, e.g., 0.07 for 7%)
        years: Number of years
        monthly_contribution: Monthly contribution amount (default: 0)

    Returns:
        Dictionary containing:
            - final_value: Total value after N years
            - total_invested: Total amount invested
            - total_gains: Investment gains
            - roi: Return on investment (as decimal)
    """
    monthly_rate = annual_rate / 12
    months = years * 12

    # Future value of initial principal
    fv_principal = principal * ((1 + annual_rate) ** years)

    # Future value of monthly contributions (annuity)
    if monthly_contribution > 0 and monthly_rate > 0:
        fv_contributions = monthly_contribution * (
            ((1 + monthly_rate) ** months - 1) / monthly_rate
        )
    else:
        fv_contributions = monthly_contribution * months

    # Calculate totals
    final_value = fv_principal + fv_contributions
    total_invested = principal + (monthly_contribution * months)
    total_gains = final_value - total_invested
    roi = (total_gains / total_invested) if total_invested > 0 else 0

    return {
        "final_value": round(final_value, 2),
        "total_invested": round(total_invested, 2),
        "total_gains": round(total_gains, 2),
        "roi": round(roi, 4)
    }


def extract_year_from_filename(filename: str) -> Optional[int]:
    """
    Extract a 4-digit year from a filename.

    Args:
        filename: Filename to parse

    Returns:
        Year as integer, or None if not found
    """
    import re

    # Look for 4-digit year (1900-2099)
    match = re.search(r'(19|20)\d{2}', filename)

    if match:
        return int(match.group(0))

    return None


def truncate_text(text: str, max_length: int = 100, suffix: str = "...") -> str:
    """
    Truncate text to a maximum length.

    Args:
        text: Text to truncate
        max_length: Maximum length (including suffix)
        suffix: Suffix to add when truncating

    Returns:
        Truncated text
    """
    if len(text) <= max_length:
        return text

    return text[:max_length - len(suffix)] + suffix


def save_json(data: Any, filepath: Path, pretty: bool = True):
    """
    Save data to JSON file.

    Args:
        data: Data to save (must be JSON-serializable)
        filepath: Path to save to
        pretty: Whether to pretty-print JSON
    """
    filepath.parent.mkdir(parents=True, exist_ok=True)

    with open(filepath, 'w', encoding='utf-8') as f:
        if pretty:
            json.dump(data, f, indent=2, ensure_ascii=False)
        else:
            json.dump(data, f, ensure_ascii=False)


def load_json(filepath: Path) -> Any:
    """
    Load data from JSON file.

    Args:
        filepath: Path to JSON file

    Returns:
        Loaded data
    """
    with open(filepath, 'r', encoding='utf-8') as f:
        return json.load(f)


def get_timestamp() -> str:
    """
    Get current timestamp as formatted string.

    Returns:
        Timestamp string (e.g., "2025-01-15_14-30-45")
    """
    return datetime.now().strftime("%Y-%m-%d_%H-%M-%S")


def validate_risk_profile(risk_profile: str) -> bool:
    """
    Validate risk profile string.

    Args:
        risk_profile: Risk profile to validate

    Returns:
        True if valid, False otherwise
    """
    valid_profiles = ["conservative", "moderate", "aggressive"]
    return risk_profile.lower() in valid_profiles


def format_citation_list(citations: List[str]) -> str:
    """
    Format a list of citations as numbered references.

    Args:
        citations: List of citation strings

    Returns:
        Formatted citation list
    """
    if not citations:
        return "No citations provided."

    formatted = ["References:"]

    for i, citation in enumerate(citations, 1):
        formatted.append(f"  [{i}] {citation}")

    return "\n".join(formatted)


if __name__ == "__main__":
    # Test helper functions
    print("Testing helper functions:\n")

    # Currency formatting
    print(f"Currency: {format_currency(1234.56)}")

    # Percentage formatting
    print(f"Percentage: {format_percentage(0.065)}")

    # Compound interest calculation
    result = calculate_compound_interest(
        principal=10000,
        annual_rate=0.07,
        years=30,
        monthly_contribution=500
    )
    print(f"\nCompound Interest Calculation:")
    print(f"  Final Value: {format_currency(result['final_value'])}")
    print(f"  Total Invested: {format_currency(result['total_invested'])}")
    print(f"  Total Gains: {format_currency(result['total_gains'])}")
    print(f"  ROI: {format_percentage(result['roi'])}")

    # Text truncation
    long_text = "This is a very long piece of text that needs to be truncated."
    print(f"\nTruncated: {truncate_text(long_text, 30)}")

    # Risk profile validation
    print(f"\nRisk validation: {validate_risk_profile('moderate')}")

    print("\n✓ All helper functions working!")
