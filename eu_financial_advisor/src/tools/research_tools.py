"""
Research Retrieval Tools for EU Financial Advisor

Wraps the RAG system for use by the LangChain agent.
Retrieves findings from financial research papers (no statistical analysis).
"""

import sys
from pathlib import Path
from typing import Optional

# Add project root to path
project_root = Path(__file__).parent.parent.parent
sys.path.insert(0, str(project_root))

from langchain.tools import tool
from config.config import RESEARCH_DIR, TOP_K_RESULTS

# Import RAG components (will handle gracefully if DB is empty)
try:
    from src.rag.retriever import ResearchRetriever
    RAG_AVAILABLE = True
except Exception as e:
    RAG_AVAILABLE = False
    RAG_ERROR = str(e)


def _get_retriever():
    """
    Get retriever instance, handling empty database gracefully.
    """
    if not RAG_AVAILABLE:
        return None

    try:
        retriever = ResearchRetriever()
        stats = retriever.get_collection_statistics()

        if stats.get('count', 0) == 0:
            return None  # Database is empty

        return retriever

    except Exception:
        return None


@tool
def retrieve_research(query: str, top_k: int = TOP_K_RESULTS) -> str:
    """
    Search financial research database for relevant papers and findings.

    Returns existing research findings from academic papers and institutional reports.
    Does NOT perform statistical analysis - only retrieves existing analyses.

    Args:
        query: Search query (e.g., "portfolio allocation moderate risk", "ETF diversification")
        top_k: Number of results to return (default: 5)

    Returns:
        Formatted string with research findings and citations (source, page number)

    Example:
        >>> retrieve_research("portfolio diversification benefits")
        "Research findings for 'portfolio diversification benefits':

        Found 3 relevant sources:

        --- Source 1 ---
        Citation: [Source: modern_portfolio_theory.pdf, p. 15]
        Relevance: 0.891

        Portfolio diversification reduces unsystematic risk without sacrificing
        expected returns. By combining assets with low correlation, investors can
        achieve better risk-adjusted returns...

        [Additional sources with citations]"
    """
    # Check if RAG system is available
    retriever = _get_retriever()

    if retriever is None:
        # Graceful fallback when no research papers are loaded
        pdf_count = len(list(RESEARCH_DIR.glob("*.pdf"))) if RESEARCH_DIR.exists() else 0

        if pdf_count == 0:
            return f"""No research papers available yet.

To enable research retrieval:
1. Add 40-50 financial research PDFs to: {RESEARCH_DIR}
2. Run: python src/rag/preprocess.py
3. Research will then be automatically available

Suggested sources:
- SSRN.com (free academic papers)
- Google Scholar (search: "EU portfolio allocation PDF")
- Vanguard Research (vanguard.com/research)
- ECB Reports (ecb.europa.eu)

The agent can still provide advice using:
- Established allocation frameworks
- Current market data (yfinance)
- Financial calculations
- Risk assessment models"""
        else:
            return f"""Research database not initialized.

Found {pdf_count} PDF(s) in {RESEARCH_DIR}

To process them:
Run: python src/rag/preprocess.py

This will:
1. Load and chunk the PDFs
2. Create embeddings
3. Store in vector database
4. Enable research retrieval

Until then, the agent uses hardcoded strategies and market data."""

    # RAG system is available - perform search
    try:
        formatted_results = retriever.retrieve_as_formatted_text(
            query=query,
            top_k=top_k
        )

        return formatted_results

    except Exception as e:
        return f"Error retrieving research: {str(e)}\n\nPlease ensure the vector database is properly initialized."


@tool
def get_historical_returns(
    asset_class: str,
    region: str = "EU",
    time_period: str = "long-term"
) -> str:
    """
    Retrieve historical return data from research papers.

    Returns findings from existing studies - NOT computed by this agent.
    Data comes from academic research and institutional reports.

    Args:
        asset_class: Type of asset ("equities", "bonds", "real_estate", "commodities")
        region: Geographic region (default: "EU")
        time_period: "long-term" (20+ years), "medium-term" (10-20 years), or "recent" (5-10 years)

    Returns:
        Historical performance data with source citations

    Example:
        >>> get_historical_returns("equities", "EU", "long-term")
        "Historical Returns: EU Equities (Long-term)

        Research Findings:

        [Source 1: european_market_returns_2024.pdf, p. 23]
        EU equity markets (1990-2023): Average annual return of 8.2%
        Standard deviation: 18.5%

        [Source 2: vanguard_eu_study.pdf, p. 45]
        Eurozone equities (1985-2020): Real return of 6.8% after inflation

        Note: Past performance does not guarantee future results.
        Data sourced from academic research, not calculated by this agent."
    """
    # Build enhanced query for RAG
    query = f"historical returns performance {asset_class} {region} markets {time_period}"

    # Check if RAG is available
    retriever = _get_retriever()

    if retriever is None:
        # Provide hardcoded estimates from well-known sources when RAG unavailable
        hardcoded_data = _get_hardcoded_historical_returns(asset_class, region, time_period)
        return hardcoded_data

    # Query RAG system
    try:
        results = retriever.retrieve_relevant_research(query, top_k=3)

        if not results:
            return _get_hardcoded_historical_returns(asset_class, region, time_period)

        # Format results
        output = f"Historical Returns: {region} {asset_class.capitalize()} ({time_period.capitalize()})\n\n"
        output += "Research Findings:\n\n"

        for result in results:
            output += f"{result['citation']}\n"
            output += f"{result['content'][:300]}...\n\n"

        output += "\nNote: Past performance does not guarantee future results."
        output += "\nData sourced from academic research, not calculated by this agent."

        return output

    except Exception as e:
        return _get_hardcoded_historical_returns(asset_class, region, time_period)


def _get_hardcoded_historical_returns(asset_class: str, region: str, time_period: str) -> str:
    """
    Fallback historical return data from well-known sources.

    Used when RAG system is unavailable.
    """
    # Hardcoded data from well-established sources
    HISTORICAL_DATA = {
        "equities": {
            "EU": {
                "return": 0.075,  # 7.5%
                "volatility": 0.18,  # 18%
                "source": "European equity markets long-term average (Credit Suisse Global Investment Returns Yearbook)"
            },
            "US": {
                "return": 0.10,  # 10%
                "volatility": 0.20,  # 20%
                "source": "U.S. stock market long-term average (Ibbotson SBBI)"
            }
        },
        "bonds": {
            "EU": {
                "return": 0.04,  # 4%
                "volatility": 0.06,  # 6%
                "source": "European government bonds long-term average (Credit Suisse)"
            },
            "US": {
                "return": 0.05,  # 5%
                "volatility": 0.07,  # 7%
                "source": "U.S. government bonds long-term average (Ibbotson SBBI)"
            }
        },
        "real_estate": {
            "EU": {
                "return": 0.06,  # 6%
                "volatility": 0.12,  # 12%
                "source": "European real estate long-term average (EPRA)"
            }
        }
    }

    asset_lower = asset_class.lower()
    region_upper = region.upper()

    # Get data or use default
    if asset_lower in HISTORICAL_DATA and region_upper in HISTORICAL_DATA[asset_lower]:
        data = HISTORICAL_DATA[asset_lower][region_upper]
    else:
        return f"""Limited historical data available for {asset_class} in {region}.

Please add research papers and run preprocessing to get detailed historical analysis.

General guideline:
- Equities: ~7-10% long-term annual return (high volatility)
- Bonds: ~3-5% long-term annual return (low volatility)
- Real Estate: ~5-7% long-term annual return (moderate volatility)

Note: These are rough estimates. Actual returns vary significantly by time period and region."""

    result = f"""Historical Returns: {region_upper} {asset_class.capitalize()} ({time_period.capitalize()})

Estimated Performance (from published research):
- Average Annual Return: {data['return']*100:.1f}%
- Volatility (Std Dev): {data['volatility']*100:.1f}%

Source: {data['source']}

⚠️ Note: This is hardcoded data from well-known sources.
For detailed, paper-specific findings:
1. Add research PDFs to: {RESEARCH_DIR}
2. Run: python src/rag/preprocess.py
3. Research retrieval will then provide specific citations

Important: Past performance does not guarantee future results."""

    return result


@tool
def find_research_on_topic(topic: str) -> str:
    """
    Find research papers discussing a specific financial topic.

    Args:
        topic: Topic to search for (e.g., "tax-efficient investing", "rebalancing strategies")

    Returns:
        List of relevant research with citations

    Example:
        >>> find_research_on_topic("rebalancing")
        "Research on 'rebalancing':

        Found 3 relevant papers:

        1. [Source: portfolio_management.pdf, p. 34]
           Discusses optimal rebalancing frequency and thresholds...

        2. [Source: vanguard_rebalancing_study.pdf, p. 12]
           Compares calendar-based vs threshold-based rebalancing..."
    """
    # Use retrieve_research with topic-enhanced query
    enhanced_query = f"research findings on {topic} in financial planning investing"

    return retrieve_research.invoke({
        "query": enhanced_query,
        "top_k": 5
    })


def test_research_tools():
    """Test research retrieval tools."""
    print("\n" + "="*80)
    print("TESTING RESEARCH RETRIEVAL TOOLS")
    print("="*80 + "\n")

    # Test 1: Basic retrieval
    print("1. Testing retrieve_research:")
    print("-" * 80)
    result = retrieve_research.invoke({
        "query": "portfolio diversification strategy",
        "top_k": 3
    })
    print(result)
    print("\n")

    # Test 2: Historical returns
    print("2. Testing get_historical_returns:")
    print("-" * 80)
    result = get_historical_returns.invoke({
        "asset_class": "equities",
        "region": "EU",
        "time_period": "long-term"
    })
    print(result)
    print("\n")

    # Test 3: Topic search
    print("3. Testing find_research_on_topic:")
    print("-" * 80)
    result = find_research_on_topic.invoke({
        "topic": "asset allocation"
    })
    print(result)
    print("\n")

    print("="*80)
    print("RESEARCH TOOLS TESTED!")
    print("="*80)
    print("\nNote: Without PDFs, tools will use fallback data.")
    print("Add PDFs and run preprocessing for full functionality.")


if __name__ == "__main__":
    test_research_tools()
