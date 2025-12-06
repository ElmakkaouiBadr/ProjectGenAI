"""
Financial Data Tools for EU Financial Advisor

Fetches real-time market data using yfinance (free, no API key required).
Focuses on EU-listed ETFs and stocks.
"""

import sys
from pathlib import Path
from typing import Optional, Dict, List

# Add project root to path
project_root = Path(__file__).parent.parent.parent
sys.path.insert(0, str(project_root))

from langchain.tools import tool
import yfinance as yf
from src.utils.helpers import format_currency, format_percentage


# Popular EU ETF tickers for quick reference
POPULAR_EU_ETFS = {
    "VWCE.DE": "Vanguard FTSE All-World UCITS ETF (Accumulating)",
    "IWDA.AS": "iShares Core MSCI World UCITS ETF",
    "EUNL.DE": "iShares Core MSCI World UCITS ETF EUR",
    "VEUR.AS": "Vanguard European Stock Index Fund",
    "VUSA.L": "Vanguard S&P 500 UCITS ETF",
    "AGGH.DE": "iShares Core Global Aggregate Bond UCITS ETF",
    "IS3N.DE": "iShares Core EURO STOXX 50 UCITS ETF",
}


@tool
def fetch_current_price(ticker: str) -> str:
    """
    Get current price and basic info for EU stock or ETF.

    Uses yfinance (free, no API key required).

    Args:
        ticker: Stock ticker symbol (e.g., "VWCE.DE" for Vanguard All-World)
                Common EU exchange suffixes:
                - .DE (Germany/Xetra)
                - .AS (Amsterdam)
                - .PA (Paris)
                - .L (London)
                - .MI (Milan)

    Returns:
        Current price, change, and basic information

    Example:
        >>> fetch_current_price("VWCE.DE")
        "Vanguard FTSE All-World UCITS ETF (VWCE.DE)

        Current Price: €105.32
        Day Change: +€0.85 (+0.81%)
        52-Week Range: €92.15 - €108.45

        Market: XETRA
        Currency: EUR

        Data source: Yahoo Finance (yfinance)
        Note: Prices may be delayed by 15-20 minutes."
    """
    try:
        # Fetch ticker data
        stock = yf.Ticker(ticker)
        info = stock.info

        # Get current price
        current_price = info.get('currentPrice') or info.get('regularMarketPrice')

        if not current_price:
            return f"Error: Unable to fetch price for {ticker}. Please verify the ticker symbol."

        # Get other relevant data
        name = info.get('longName', ticker)
        currency = info.get('currency', 'EUR')
        exchange = info.get('exchange', 'Unknown')

        # Day change
        previous_close = info.get('previousClose')
        if previous_close:
            change = current_price - previous_close
            change_percent = (change / previous_close) * 100
        else:
            change = None
            change_percent = None

        # 52-week range
        fifty_two_week_low = info.get('fiftyTwoWeekLow')
        fifty_two_week_high = info.get('fiftyTwoWeekHigh')

        # Build response
        result = f"""{name} ({ticker})

Current Price: {currency} {current_price:.2f}"""

        if change is not None:
            sign = "+" if change >= 0 else ""
            result += f"\nDay Change: {sign}{currency} {change:.2f} ({sign}{change_percent:.2f}%)"

        if fifty_two_week_low and fifty_two_week_high:
            result += f"\n52-Week Range: {currency} {fifty_two_week_low:.2f} - {currency} {fifty_two_week_high:.2f}"

        result += f"\n\nMarket: {exchange}"
        result += f"\nCurrency: {currency}"

        result += """\n\nData source: Yahoo Finance (yfinance)
Note: Prices may be delayed by 15-20 minutes."""

        return result

    except Exception as e:
        return f"Error fetching data for {ticker}: {str(e)}\n\nPlease verify the ticker symbol is correct."


@tool
def get_etf_info(ticker: str) -> str:
    """
    Get detailed ETF information using yfinance.

    Args:
        ticker: ETF ticker symbol (e.g., "VWCE.DE")

    Returns:
        Detailed ETF information including expense ratio, description, and holdings

    Example:
        >>> get_etf_info("VWCE.DE")
        "Vanguard FTSE All-World UCITS ETF

        Type: ETF
        Asset Class: Equity
        Geographic Focus: Global

        Expense Ratio: 0.22%

        Description:
        Tracks FTSE All-World Index, providing exposure to large and mid-cap
        stocks from developed and emerging markets.

        Holdings: 3,700+ stocks
        Top Holdings Available: Yes

        Data source: Yahoo Finance"
    """
    try:
        # Fetch ETF data
        etf = yf.Ticker(ticker)
        info = etf.info

        name = info.get('longName', ticker)
        category = info.get('category', 'Unknown')
        quote_type = info.get('quoteType', 'ETF')

        # Get expense ratio (often in basis points, need to convert)
        expense_ratio = info.get('annualReportExpenseRatio')
        if expense_ratio:
            expense_ratio_str = format_percentage(expense_ratio)
        else:
            expense_ratio_str = "Not available"

        # Get description
        description = info.get('longBusinessSummary', 'No description available')

        # Get holdings info
        total_assets = info.get('totalAssets')
        holdings_count = info.get('fundFamily', 'Unknown')

        # Build response
        result = f"""{name}

Type: {quote_type}
Category: {category}

Expense Ratio: {expense_ratio_str}

Description:
{description[:500]}{"..." if len(description) > 500 else ""}
"""

        if total_assets:
            result += f"\nTotal Assets: {format_currency(total_assets)}"

        result += f"""

Data source: Yahoo Finance (yfinance)

Note: For complete fund details, visit the fund provider's website or prospectus."""

        return result

    except Exception as e:
        return f"Error fetching ETF info for {ticker}: {str(e)}"


@tool
def compare_etfs(tickers: str) -> str:
    """
    Compare multiple ETFs side-by-side.

    Args:
        tickers: Comma-separated list of ETF tickers (e.g., "VWCE.DE,IWDA.AS,EUNL.DE")

    Returns:
        Comparison table of key metrics

    Example:
        >>> compare_etfs("VWCE.DE,IWDA.AS")
        "ETF Comparison:

        1. VWCE.DE - Vanguard FTSE All-World
           Price: €105.32 | Expense Ratio: 0.22% | YTD Return: +12.5%

        2. IWDA.AS - iShares Core MSCI World
           Price: €84.15 | Expense Ratio: 0.20% | YTD Return: +11.8%

        Data source: Yahoo Finance"
    """
    # Parse tickers
    ticker_list = [t.strip() for t in tickers.split(',')]

    if len(ticker_list) > 5:
        return "Error: Maximum 5 ETFs can be compared at once."

    result = "ETF Comparison:\n\n"

    for i, ticker in enumerate(ticker_list, 1):
        try:
            etf = yf.Ticker(ticker)
            info = etf.info

            name = info.get('longName', ticker)
            # Truncate long names
            if len(name) > 50:
                name = name[:47] + "..."

            current_price = info.get('currentPrice') or info.get('regularMarketPrice', 'N/A')
            currency = info.get('currency', 'EUR')
            expense_ratio = info.get('annualReportExpenseRatio')

            # YTD return
            ytd_return = info.get('ytdReturn')

            result += f"{i}. {ticker} - {name}\n"

            if isinstance(current_price, (int, float)):
                result += f"   Price: {currency} {current_price:.2f}"
            else:
                result += f"   Price: {current_price}"

            if expense_ratio:
                result += f" | Expense Ratio: {format_percentage(expense_ratio)}"

            if ytd_return:
                result += f" | YTD Return: {format_percentage(ytd_return)}"

            result += "\n\n"

        except Exception as e:
            result += f"{i}. {ticker} - Error: {str(e)}\n\n"

    result += "Data source: Yahoo Finance (yfinance)\n"
    result += "Note: Compare expense ratios, tracking error, and liquidity when choosing ETFs."

    return result


@tool
def get_popular_eu_etfs() -> str:
    """
    Get a list of popular EU-domiciled ETFs for reference.

    Returns:
        List of commonly recommended EU ETFs with tickers

    Example:
        >>> get_popular_eu_etfs()
        "Popular EU-Domiciled ETFs:

        Global Equity:
        - VWCE.DE: Vanguard FTSE All-World UCITS ETF
        - IWDA.AS: iShares Core MSCI World UCITS ETF

        European Equity:
        - VEUR.AS: Vanguard European Stock Index Fund

        Bonds:
        - AGGH.DE: iShares Core Global Aggregate Bond UCITS ETF

        Source: Common recommendations from European investment communities"
    """
    result = """Popular EU-Domiciled ETFs:

Global Equity (All-World):
- VWCE.DE: Vanguard FTSE All-World UCITS ETF (Accumulating)
  • ~3,700 stocks from developed + emerging markets
  • Expense ratio: 0.22%
  • Accumulating (reinvests dividends)

- IWDA.AS: iShares Core MSCI World UCITS ETF
  • ~1,500 stocks from developed markets
  • Expense ratio: 0.20%
  • Accumulating

Developed Markets:
- EUNL.DE: iShares Core MSCI World UCITS ETF EUR
  • EUR-hedged version
  • Same holdings as IWDA

European Markets:
- VEUR.AS: Vanguard European Stock Index Fund
  • ~1,300 European stocks
  • Expense ratio: 0.10%

- IS3N.DE: iShares Core EURO STOXX 50 UCITS ETF
  • 50 largest Eurozone companies
  • Expense ratio: 0.10%

U.S. Markets:
- VUSA.L: Vanguard S&P 500 UCITS ETF
  • 500 largest U.S. companies
  • Expense ratio: 0.07%

Bonds:
- AGGH.DE: iShares Core Global Aggregate Bond UCITS ETF
  • Global bond exposure
  • Expense ratio: 0.10%

Source: Common recommendations from r/EuropeFIRE and European investment communities

Note: All listed are UCITS-compliant (EU investor protection regulations).
Always check current expense ratios and performance before investing."""

    return result


@tool
def search_etf_by_name(search_term: str) -> str:
    """
    Search for ETF ticker by name or keywords.

    Args:
        search_term: Search keywords (e.g., "world equity", "europe bonds")

    Returns:
        Matching ETFs from popular list

    Example:
        >>> search_etf_by_name("world")
        "Matching ETFs for 'world':

        - VWCE.DE: Vanguard FTSE All-World UCITS ETF
        - IWDA.AS: iShares Core MSCI World UCITS ETF
        - EUNL.DE: iShares Core MSCI World UCITS ETF EUR"
    """
    search_lower = search_term.lower()

    matches = []
    for ticker, name in POPULAR_EU_ETFS.items():
        if search_lower in name.lower() or search_lower in ticker.lower():
            matches.append((ticker, name))

    if not matches:
        return f"No matching ETFs found for '{search_term}'.\n\nTry broader terms like: 'world', 'europe', 'bond', 'equity'"

    result = f"Matching ETFs for '{search_term}':\n\n"
    for ticker, name in matches:
        result += f"- {ticker}: {name}\n"

    result += "\nUse fetch_current_price(ticker) or get_etf_info(ticker) for more details."

    return result


def test_financial_data_tools():
    """Test all financial data tools."""
    print("\n" + "="*80)
    print("TESTING FINANCIAL DATA TOOLS")
    print("="*80 + "\n")

    # Test 1: Popular ETFs
    print("1. Testing get_popular_eu_etfs:")
    print("-" * 80)
    result = get_popular_eu_etfs.invoke({})
    print(result)
    print("\n")

    # Test 2: Fetch Current Price (may fail if no internet)
    print("2. Testing fetch_current_price (VWCE.DE):")
    print("-" * 80)
    try:
        result = fetch_current_price.invoke({"ticker": "VWCE.DE"})
        print(result)
    except Exception as e:
        print(f"Note: Requires internet connection. Error: {e}")
    print("\n")

    # Test 3: Search ETF
    print("3. Testing search_etf_by_name:")
    print("-" * 80)
    result = search_etf_by_name.invoke({"search_term": "world"})
    print(result)
    print("\n")

    print("="*80)
    print("FINANCIAL DATA TOOLS TESTED!")
    print("="*80)
    print("\nNote: Some tests require internet connection to fetch live data.")


if __name__ == "__main__":
    test_financial_data_tools()
