"""
Main entry point for EU Financial Advisor AI Agent
"""
import sys
import argparse
from pathlib import Path

# Add project root to path
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

from config.config import validate_config, LLM_MODEL, LLM_PROVIDER, RESEARCH_DIR


def show_status():
    """Display system status."""
    print("\n" + "="*80)
    print("EU FINANCIAL ADVISOR - SYSTEM STATUS")
    print("="*80 + "\n")

    # Configuration
    print("📋 CONFIGURATION:")
    try:
        validate_config()
        print(f"  ✓ LLM Provider: {LLM_PROVIDER}")
        print(f"  ✓ LLM Model: {LLM_MODEL}")
    except ValueError as e:
        print(f"  ❌ Configuration error: {e}")
        return False

    # RAG System
    print("\n📚 RAG SYSTEM:")
    try:
        from src.rag.vector_store import ChromaDBManager
        manager = ChromaDBManager()
        stats = manager.get_collection_stats()
        print(f"  ✓ Vector database: {stats['count']} documents")
        if stats['count'] == 0:
            print(f"  ⚠️  No documents loaded - add PDFs to {RESEARCH_DIR}")
    except Exception as e:
        print(f"  ⚠️  RAG system: Not initialized ({str(e)[:50]}...)")

    # Tools
    print("\n🔧 TOOLS:")
    try:
        from src.tools import calculations, allocation, financial_data, research_tools
        print("  ✓ Calculation tools (4 tools)")
        print("  ✓ Allocation tools (3 tools)")
        print("  ✓ Financial data tools (5 tools)")
        print("  ✓ Research tools (3 tools)")
        print("  Total: 15 tools ready")
    except Exception as e:
        print(f"  ❌ Tools error: {e}")
        return False

    # Agent
    print("\n🤖 AGENT:")
    try:
        from src.agents.financial_advisor import FinancialAdvisorAgent
        print("  ✓ Agent ready to start")
    except Exception as e:
        print(f"  ❌ Agent error: {e}")
        return False

    print("\n" + "="*80)
    print("SYSTEM STATUS: READY ✓")
    print("="*80 + "\n")

    return True


def start_chat():
    """Start interactive chat with the agent."""
    from src.agents.financial_advisor import FinancialAdvisorAgent

    try:
        agent = FinancialAdvisorAgent(verbose=False)
        agent.chat()
    except Exception as e:
        print(f"\n❌ Error starting agent: {e}")
        print("\nPlease check:")
        print("1. Ollama is running: ollama serve")
        print("2. Model is available: ollama list")
        print("3. Configuration is correct in .env")
        sys.exit(1)


def run_test_queries():
    """Run test queries to verify agent functionality."""
    from src.agents.financial_advisor import FinancialAdvisorAgent

    print("\n" + "="*80)
    print("RUNNING TEST QUERIES")
    print("="*80 + "\n")

    try:
        agent = FinancialAdvisorAgent(verbose=True)

        test_queries = [
            "What are some popular EU ETFs?",
            "I'm 30 years old. What risk profile should I have?",
            "Calculate how much €500/month for 30 years at 7% will grow to."
        ]

        for i, query in enumerate(test_queries, 1):
            print(f"\n{'='*80}")
            print(f"Query {i}: {query}")
            print('='*80 + "\n")

            result = agent.query(query)
            print(f"Response:\n{result['output']}")

            print(f"\n(Used {len(result.get('intermediate_steps', []))} tools)")

        print("\n" + "="*80)
        print("TEST COMPLETE ✓")
        print("="*80)

    except Exception as e:
        print(f"\n❌ Test failed: {e}")
        sys.exit(1)


def main():
    """Main entry point with command-line arguments."""
    parser = argparse.ArgumentParser(
        description="EU Financial Advisor AI Agent",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python src/main.py              # Start interactive chat
  python src/main.py --status     # Show system status
  python src/main.py --test       # Run test queries
        """
    )

    parser.add_argument(
        '--status',
        action='store_true',
        help='Show system status and exit'
    )

    parser.add_argument(
        '--test',
        action='store_true',
        help='Run test queries and exit'
    )

    args = parser.parse_args()

    # Show status
    if args.status:
        show_status()
        return

    # Run tests
    if args.test:
        if not show_status():
            print("\n❌ System not ready. Fix errors above before testing.")
            sys.exit(1)
        run_test_queries()
        return

    # Default: Start chat
    print("\n" + "="*80)
    print("EU FINANCIAL ADVISOR AI AGENT")
    print("="*80)

    # Validate configuration first
    try:
        validate_config()
    except ValueError as e:
        print(f"\n❌ Configuration error: {e}")
        print("\nPlease check your .env file configuration.")
        sys.exit(1)

    print(f"\n✓ Configuration validated")
    print(f"✓ Using: {LLM_PROVIDER} - {LLM_MODEL}")

    # Check Ollama
    if LLM_PROVIDER == "ollama":
        print("\n⚠️  Make sure Ollama is running:")
        print("   Run: ollama serve")
        print("   Check: ollama list")

    print("\nStarting agent...")

    # Start chat
    start_chat()


if __name__ == "__main__":
    main()
