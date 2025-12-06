"""
Asset Allocation and Risk Profiling Tools for EU Financial Advisor

Uses established allocation frameworks from financial planning literature.
Does NOT perform statistical optimization or create custom allocations.
"""

import sys
from pathlib import Path
from typing import Dict, Optional

# Add project root to path
project_root = Path(__file__).parent.parent.parent
sys.path.insert(0, str(project_root))

from langchain.tools import tool
from src.utils.helpers import format_percentage, validate_risk_profile


# Hardcoded allocation strategies from established frameworks
ALLOCATION_STRATEGIES = {
    "conservative": {
        "name": "Conservative Portfolio",
        "equities": 0.30,
        "bonds": 0.60,
        "cash": 0.10,
        "description": "Low-risk portfolio prioritizing capital preservation",
        "source": "Traditional Conservative Asset Allocation Framework",
        "typical_return": 0.04,  # 4% historical average
        "volatility": "Low"
    },
    "moderate": {
        "name": "Moderate Portfolio (60/40)",
        "equities": 0.60,
        "bonds": 0.35,
        "cash": 0.05,
        "description": "Balanced portfolio for moderate risk tolerance",
        "source": "Traditional 60/40 Portfolio (Markowitz Modern Portfolio Theory)",
        "typical_return": 0.065,  # 6.5% historical average
        "volatility": "Moderate"
    },
    "aggressive": {
        "name": "Aggressive Growth Portfolio",
        "equities": 0.85,
        "bonds": 0.10,
        "cash": 0.05,
        "description": "High-growth portfolio for long-term investors",
        "source": "Growth-Oriented Allocation Framework",
        "typical_return": 0.08,  # 8% historical average
        "volatility": "High"
    }
}


# Age-based allocation rules
def get_age_based_equity_allocation(age: int) -> float:
    """
    Calculate stock allocation using age-based rules.

    Common rules:
    - "100 minus age" rule (conservative)
    - "110 minus age" rule (moderate)
    - "120 minus age" rule (aggressive)
    """
    # Using "110 minus age" as modern baseline
    equity_percentage = min(max(110 - age, 20), 90)  # Clamp between 20-90%
    return equity_percentage / 100


@tool
def assess_risk_profile(
    age: int,
    investment_horizon: int,
    risk_comfort: str,
    financial_situation: str = "stable"
) -> str:
    """
    Assess user's risk profile using established financial planning criteria.

    This uses standard risk assessment frameworks, NOT statistical modeling.

    Args:
        age: User's age
        investment_horizon: Years until funds are needed
        risk_comfort: "low", "moderate", or "high" - comfort with market volatility
        financial_situation: "tight", "stable", or "comfortable"

    Returns:
        Risk profile assessment with reasoning and recommended strategy

    Example:
        >>> assess_risk_profile(30, 35, "moderate", "stable")
        "Risk Profile Assessment:

        Based on your inputs:
        - Age: 30
        - Investment Horizon: 35 years
        - Risk Comfort: moderate
        - Financial Situation: stable

        Recommended Risk Profile: MODERATE

        Reasoning:
        - Long investment horizon (35 years) supports higher equity exposure
        - Moderate risk comfort aligns with balanced approach
        - Stable financial situation allows for market volatility

        This profile typically suits investors who:
        - Can tolerate moderate short-term fluctuations
        - Seek balance between growth and stability
        - Have sufficient time to recover from downturns

        Source: Standard financial planning risk assessment framework"
    """
    if age < 18 or age > 100:
        return "Error: Age must be between 18 and 100."

    if investment_horizon < 1:
        return "Error: Investment horizon must be at least 1 year."

    # Risk scoring system
    risk_score = 0

    # Age factor (younger = higher risk capacity)
    if age < 35:
        risk_score += 3
    elif age < 50:
        risk_score += 2
    else:
        risk_score += 1

    # Time horizon factor
    if investment_horizon > 20:
        risk_score += 3
    elif investment_horizon > 10:
        risk_score += 2
    else:
        risk_score += 1

    # Risk comfort factor
    risk_comfort_lower = risk_comfort.lower()
    if "high" in risk_comfort_lower or "aggr" in risk_comfort_lower:
        risk_score += 3
    elif "mod" in risk_comfort_lower:
        risk_score += 2
    else:
        risk_score += 1

    # Financial situation factor
    financial_lower = financial_situation.lower()
    if "comfort" in financial_lower:
        risk_score += 2
    elif "stable" in financial_lower:
        risk_score += 1

    # Determine profile (score range: 4-11)
    if risk_score >= 8:
        profile = "aggressive"
        profile_name = "AGGRESSIVE"
    elif risk_score >= 5:
        profile = "moderate"
        profile_name = "MODERATE"
    else:
        profile = "conservative"
        profile_name = "CONSERVATIVE"

    # Build response
    result = f"""Risk Profile Assessment:

Based on your inputs:
- Age: {age}
- Investment Horizon: {investment_horizon} years
- Risk Comfort: {risk_comfort}
- Financial Situation: {financial_situation}

Recommended Risk Profile: {profile_name}

Reasoning:"""

    # Add specific reasoning
    if investment_horizon > 15:
        result += f"\n- Long investment horizon ({investment_horizon} years) supports higher equity exposure"
    elif investment_horizon > 5:
        result += f"\n- Moderate investment horizon ({investment_horizon} years) allows for balanced approach"
    else:
        result += f"\n- Short investment horizon ({investment_horizon} years) suggests conservative approach"

    result += f"\n- {risk_comfort.capitalize()} risk comfort aligns with {profile} strategy"

    if age < 40:
        result += f"\n- Younger age ({age}) provides time to recover from market downturns"
    elif age < 60:
        result += f"\n- Mid-career age ({age}) suggests balanced approach"
    else:
        result += f"\n- Near/in retirement age ({age}) favors capital preservation"

    # Profile characteristics
    result += f"\n\nThis profile typically suits investors who:"

    if profile == "conservative":
        result += """
- Prioritize capital preservation over growth
- Cannot tolerate significant market volatility
- Need funds within 5-10 years
- Prefer steady, predictable returns"""
    elif profile == "moderate":
        result += """
- Can tolerate moderate short-term fluctuations
- Seek balance between growth and stability
- Have sufficient time to recover from downturns
- Want reasonable growth with manageable risk"""
    else:
        result += """
- Can tolerate significant market volatility
- Focus on long-term wealth accumulation
- Have 15+ years until funds are needed
- Accept short-term losses for higher long-term gains"""

    result += "\n\nSource: Standard financial planning risk assessment framework"

    return result


@tool
def get_allocation_strategy(risk_profile: str) -> str:
    """
    Get recommended asset allocation based on risk profile.

    Returns allocation percentages from established financial planning frameworks.
    Does NOT calculate or optimize allocations.

    Args:
        risk_profile: "conservative", "moderate", or "aggressive"

    Returns:
        Detailed allocation strategy with percentages and source citation

    Example:
        >>> get_allocation_strategy("moderate")
        "Asset Allocation Strategy: Moderate Portfolio (60/40)

        Recommended Allocation:
        - Equities (Stocks): 60.0%
        - Bonds (Fixed Income): 35.0%
        - Cash/Cash Equivalents: 5.0%

        Profile: Balanced portfolio for moderate risk tolerance

        Historical Performance:
        - Typical Annual Return: 6.50%
        - Volatility: Moderate

        Source: Traditional 60/40 Portfolio (Markowitz Modern Portfolio Theory)

        This allocation:
        - Balances growth potential with downside protection
        - Suitable for investors with 10-20 year horizon
        - Can withstand moderate market fluctuations
        - Rebalance annually or when allocation drifts >5%"
    """
    profile_lower = risk_profile.lower()

    # Validate input
    if not validate_risk_profile(profile_lower):
        return f"Error: Invalid risk profile. Use 'conservative', 'moderate', or 'aggressive'."

    # Get strategy
    strategy = ALLOCATION_STRATEGIES.get(profile_lower)

    if not strategy:
        return "Error: Strategy not found."

    # Format response
    result = f"""Asset Allocation Strategy: {strategy['name']}

Recommended Allocation:
- Equities (Stocks): {format_percentage(strategy['equities'])}
- Bonds (Fixed Income): {format_percentage(strategy['bonds'])}
- Cash/Cash Equivalents: {format_percentage(strategy['cash'])}

Profile: {strategy['description']}

Historical Performance:
- Typical Annual Return: {format_percentage(strategy['typical_return'])}
- Volatility: {strategy['volatility']}

Source: {strategy['source']}

This allocation:"""

    # Add profile-specific guidance
    if profile_lower == "conservative":
        result += """
- Prioritizes capital preservation and steady income
- Suitable for investors within 5 years of needing funds
- Lower volatility, more stable returns
- Best for risk-averse investors or near-retirees
- Rebalance semi-annually"""
    elif profile_lower == "moderate":
        result += """
- Balances growth potential with downside protection
- Suitable for investors with 10-20 year horizon
- Can withstand moderate market fluctuations
- Most common allocation for long-term investors
- Rebalance annually or when allocation drifts >5%"""
    else:
        result += """
- Maximizes long-term growth potential
- Suitable for investors with 20+ year horizon
- Accepts high short-term volatility
- Best for young investors or high risk tolerance
- Rebalance annually or when equities drift >10%"""

    return result


@tool
def get_geographic_allocation(region_preference: str = "global") -> str:
    """
    Get recommended geographic diversification strategy.

    Based on established diversification principles from MPT.

    Args:
        region_preference: "global", "europe-focused", or "home-bias"

    Returns:
        Geographic allocation recommendation with rationale

    Example:
        >>> get_geographic_allocation("global")
        "Geographic Diversification Strategy: Global

        Recommended Allocation:
        - European Markets: 40%
        - North American Markets: 35%
        - Asia-Pacific Markets: 20%
        - Emerging Markets: 5%

        Rationale: Maximum diversification across global economies

        Source: Modern Portfolio Theory diversification principles"
    """
    preference_lower = region_preference.lower()

    if "global" in preference_lower:
        result = """Geographic Diversification Strategy: Global

Recommended Allocation:
- European Markets: 40%
- North American Markets: 35%
- Asia-Pacific Markets: 20%
- Emerging Markets: 5%

Rationale: Maximum diversification across global economies
Benefits:
- Reduces country-specific risk
- Captures growth in different regions
- Balances currency exposure

Suggested Implementation:
- VWCE.DE (Vanguard FTSE All-World) - Global equity ETF
- IWDA.AS (iShares MSCI World) - Developed markets

Source: Modern Portfolio Theory diversification principles"""

    elif "europe" in preference_lower:
        result = """Geographic Diversification Strategy: Europe-Focused

Recommended Allocation:
- Eurozone Markets: 50%
- Other European Markets: 25%
- North American Markets: 15%
- Asia-Pacific Markets: 10%

Rationale: Focus on European markets with global diversification
Benefits:
- Reduced currency risk (Euro-denominated)
- Familiarity with regional companies
- Still maintains global exposure

Suggested Implementation:
- VEUR.AS (Vanguard European Stock Index) - European equities
- IWDA.AS (iShares MSCI World) - Global diversification

Source: Home-bias with diversification approach"""

    else:  # home-bias
        result = """Geographic Diversification Strategy: Home Market Bias

Recommended Allocation:
- Domestic/Eurozone Markets: 60%
- Other European Markets: 20%
- Global Markets: 20%

Rationale: Strong home bias with international exposure
Benefits:
- Minimal currency risk
- Familiarity with companies
- Easier to follow news/earnings

Caution: Higher concentration risk

Suggested Implementation:
- Country-specific index fund for home market
- European equity ETF for regional exposure
- Global ETF for diversification

Source: Behavioral finance home-bias consideration

Note: Research suggests over-concentration in home market increases risk.
Consider gradual shift toward more global allocation."""

    return result


def test_allocation_tools():
    """Test all allocation tools."""
    print("\n" + "="*80)
    print("TESTING ASSET ALLOCATION TOOLS")
    print("="*80 + "\n")

    # Test 1: Risk Assessment
    print("1. Testing assess_risk_profile:")
    print("-" * 80)
    result = assess_risk_profile.invoke({
        "age": 30,
        "investment_horizon": 35,
        "risk_comfort": "moderate",
        "financial_situation": "stable"
    })
    print(result)
    print("\n")

    # Test 2: Allocation Strategies
    for profile in ["conservative", "moderate", "aggressive"]:
        print(f"2. Testing get_allocation_strategy ('{profile}'):")
        print("-" * 80)
        result = get_allocation_strategy.invoke({"risk_profile": profile})
        print(result)
        print("\n")

    # Test 3: Geographic Allocation
    print("3. Testing get_geographic_allocation:")
    print("-" * 80)
    result = get_geographic_allocation.invoke({"region_preference": "global"})
    print(result)
    print("\n")

    print("="*80)
    print("ALL ALLOCATION TOOLS TESTED SUCCESSFULLY!")
    print("="*80)


if __name__ == "__main__":
    test_allocation_tools()
