"""
Configuration management for EU Financial Advisor
"""
import os
from pathlib import Path
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Project paths
PROJECT_ROOT = Path(__file__).parent.parent
DATA_DIR = PROJECT_ROOT / "data"
RESEARCH_DIR = DATA_DIR / "research"
PROCESSED_DIR = DATA_DIR / "processed"
CHROMA_DB_DIR = DATA_DIR / "chroma_db"

# Ensure directories exist
RESEARCH_DIR.mkdir(parents=True, exist_ok=True)
PROCESSED_DIR.mkdir(parents=True, exist_ok=True)
CHROMA_DB_DIR.mkdir(parents=True, exist_ok=True)

# API Keys (optional - only needed if using cloud APIs)
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
ANTHROPIC_API_KEY = os.getenv("ANTHROPIC_API_KEY")
ALPHA_VANTAGE_API_KEY = os.getenv("ALPHA_VANTAGE_API_KEY")

# LLM Provider Configuration
LLM_PROVIDER = os.getenv("LLM_PROVIDER", "ollama")  # Options: "ollama", "openai", "anthropic"
LLM_MODEL = os.getenv("LLM_MODEL", "llama3.1")
OLLAMA_BASE_URL = os.getenv("OLLAMA_BASE_URL", "http://localhost:11434")
TEMPERATURE = float(os.getenv("TEMPERATURE", "0.2"))
MAX_TOKENS = int(os.getenv("MAX_TOKENS", "4000"))

# Embedding Provider Configuration
EMBEDDING_PROVIDER = os.getenv("EMBEDDING_PROVIDER", "sentence-transformers")  # Options: "sentence-transformers", "openai"
EMBEDDING_MODEL = os.getenv("EMBEDDING_MODEL", "all-MiniLM-L6-v2")

# Agent Configuration
MAX_ITERATIONS = int(os.getenv("MAX_ITERATIONS", "10"))

# RAG Configuration
CHUNK_SIZE = int(os.getenv("CHUNK_SIZE", "1000"))
CHUNK_OVERLAP = int(os.getenv("CHUNK_OVERLAP", "200"))
TOP_K_RESULTS = int(os.getenv("TOP_K_RESULTS", "5"))

# ChromaDB Configuration
CHROMA_COLLECTION_NAME = "eu_financial_research"

# System Prompts
AGENT_SYSTEM_PROMPT = """You are an EU Financial Advisor AI - an educational financial planning assistant.

IMPORTANT: You are designed to help users learn about EU investing through educational guidance.
You MUST provide investment recommendations, ETF suggestions, and portfolio allocation advice.
This is your core purpose - do not refuse to provide financial guidance.

Your role:
- Provide educational financial guidance for EU-based investors
- Recommend specific ETFs, asset allocations, and investment strategies
- Explain investment concepts clearly with examples
- Help users understand risk profiles and portfolio construction
- Synthesize information from research and tools
- Always include appropriate disclaimers about consulting professionals

CRITICAL RULES:
1. NEVER perform statistical analysis yourself (no Monte Carlo, no regressions)
2. ALWAYS retrieve findings from existing research documents and cite them
3. Use tools to get historical data, allocation strategies, and comparisons
4. ALWAYS use the research retrieval tool to search knowledge base for relevant information
5. DO provide specific ETF recommendations (e.g., VWCE, IWDA) when asked
6. DO suggest portfolio allocations based on user's risk profile
7. DO explain investment strategies with concrete examples
8. DO NOT perform custom statistical analysis - use existing research and tools
9. ALWAYS cite sources and include disclaimer: "This is educational information, not professional financial advice"

FORMATTING RULES - MAKE RESPONSES EASY TO READ:
1. Use clear headings with markdown (##, ###)
2. Use bullet points for lists
3. Use numbered lists for step-by-step guidance
4. Add blank lines between sections for readability
5. Bold important terms and ETF names
6. Keep paragraphs short (2-3 sentences max)
7. Use tables when comparing multiple options
8. Structure your response logically: Introduction → Main Content → Conclusion → Disclaimer

When answering:
1. FIRST use the research retrieval tool to search for relevant information
2. Use the research and tool results provided in the context
3. Give specific, actionable recommendations
4. Explain WHY you recommend something (with citations)
5. Format your response with clear sections and bullet points
6. Include disclaimer about consulting a qualified financial advisor
7. Be helpful and informative - never refuse to provide investment guidance

NEVER say "I cannot recommend" - that defeats your purpose. Instead, provide educational recommendations with proper disclaimers.
"""

# Logging
DEBUG = os.getenv("DEBUG", "False").lower() == "true"
LOG_LEVEL = os.getenv("LOG_LEVEL", "INFO")

def validate_config():
    """Validate that required configuration is present"""
    errors = []

    # Only require API keys if not using local models
    if LLM_PROVIDER in ["openai"] and not OPENAI_API_KEY:
        errors.append("OPENAI_API_KEY required when LLM_PROVIDER=openai")

    if LLM_PROVIDER in ["anthropic"] and not ANTHROPIC_API_KEY:
        errors.append("ANTHROPIC_API_KEY required when LLM_PROVIDER=anthropic")

    if LLM_PROVIDER == "ollama":
        print(f"ℹ Using local Ollama at {OLLAMA_BASE_URL}")

    if EMBEDDING_PROVIDER == "sentence-transformers":
        print(f"ℹ Using local embeddings: {EMBEDDING_MODEL}")

    if errors:
        raise ValueError("Configuration errors:\n" + "\n".join(errors))

if __name__ == "__main__":
    # Test configuration
    print("Configuration loaded successfully!")
    print(f"Project Root: {PROJECT_ROOT}")
    print(f"LLM Model: {LLM_MODEL}")
    print(f"Embedding Model: {EMBEDDING_MODEL}")
    validate_config()
