# Setup Guide for EU Financial Advisor

## Prerequisites

- Python 3.10 or higher
- pip (Python package installer)
- Git (optional, for version control)

## Step-by-Step Setup

### 1. Navigate to Project Directory

```bash
cd eu_financial_advisor
```

### 2. Create Virtual Environment

**On Mac/Linux:**
```bash
python3 -m venv venv
source venv/bin/activate
```

**On Windows:**
```bash
python -m venv venv
venv\Scripts\activate
```

You should see `(venv)` in your terminal prompt.

### 3. Install Dependencies

```bash
pip install --upgrade pip
pip install -r requirements.txt
```

This will install all required packages (~5-10 minutes).

### 4. Configure Environment Variables

```bash
# Copy the example file
cp .env.example .env
```

**Edit `.env` file** and add your API keys:

```bash
# Required: At least one LLM API key
OPENAI_API_KEY=sk-proj-...your-key-here...
# OR
ANTHROPIC_API_KEY=sk-ant-...your-key-here...

# Optional: Financial data API
ALPHA_VANTAGE_API_KEY=your-key-here  # Get free at alphavantage.co
```

**Getting API Keys:**

- **OpenAI**: https://platform.openai.com/api-keys
- **Anthropic (Claude)**: https://console.anthropic.com/
- **Alpha Vantage** (optional): https://www.alphavantage.co/support/#api-key

### 5. Test the Setup

```bash
python src/main.py
```

You should see:
```
============================================================
EU Financial Advisor AI Agent
============================================================

✓ Configuration validated
✓ Using LLM: gpt-4o-mini
```

### 6. Test with Jupyter Notebook

```bash
jupyter notebook notebooks/01_experimentation.ipynb
```

Run through the test cells to verify:
- ✓ LLM connection works
- ✓ yfinance can fetch data
- ✓ ChromaDB is working

## Project Structure Overview

```
eu_financial_advisor/
├── config/
│   └── config.py           # Configuration settings
├── data/
│   ├── research/          # Place PDF research papers here
│   ├── processed/         # Auto-generated processed documents
│   └── chroma_db/         # Auto-generated vector database
├── src/
│   ├── agents/           # Agent logic (to be implemented)
│   ├── tools/            # Tool functions (to be implemented)
│   ├── rag/              # RAG pipeline (to be implemented)
│   ├── utils/            # Helper utilities (to be implemented)
│   └── main.py           # Main entry point
├── notebooks/            # Jupyter notebooks for testing
├── tests/               # Unit tests (to be implemented)
├── .env                 # Your API keys (don't commit!)
├── .env.example        # Template for .env
├── requirements.txt    # Python dependencies
└── README.md          # Project documentation
```

## Next Steps

### Week 1: Data Collection

1. **Find and download 40-50 financial research papers** on:
   - Portfolio theory and asset allocation
   - EU market performance studies
   - Risk profiling frameworks
   - ETF comparison studies

2. **Save PDFs to** `data/research/`

3. **Sources to check:**
   - SSRN (ssrn.com) - Academic finance papers
   - ECB reports (ecb.europa.eu)
   - Vanguard research (vanguard.com/research)
   - BlackRock insights (blackrock.com/insights)
   - arXiv.org finance section

### Week 2: Build RAG Pipeline

You'll create:
- `src/rag/preprocess.py` - Process PDFs
- `src/rag/vector_store.py` - ChromaDB interface
- `src/rag/retriever.py` - Query the database

### Week 3: Build Tool Functions

You'll create:
- `src/tools/research_tools.py` - RAG queries
- `src/tools/financial_data.py` - Market data
- `src/tools/allocation.py` - Strategy functions
- `src/tools/calculations.py` - Simple math

### Week 4: Build Agent

You'll create:
- `src/agents/financial_advisor.py` - Main agent
- Test and iterate

### Week 5: Build Interface

You'll create:
- Simple Streamlit UI
- OR command-line interface

## Troubleshooting

### "Module not found" errors
```bash
# Make sure venv is activated
source venv/bin/activate  # Mac/Linux
# or
venv\Scripts\activate  # Windows

# Reinstall dependencies
pip install -r requirements.txt
```

### "No API key found"
- Check that `.env` file exists (not `.env.example`)
- Check that API keys are correct
- Restart your terminal/IDE after editing `.env`

### ChromaDB errors
```bash
# Clear the database and start fresh
rm -rf data/chroma_db/
python src/main.py
```

## Getting Help

- Check the [Architecture Document](../docs/architecture.md)
- Review example notebooks in `notebooks/`
- Ask team members (Mies or Badr)

## Development Workflow

1. **Always activate venv first**
   ```bash
   source venv/bin/activate
   ```

2. **Work in notebooks for experimentation**
   ```bash
   jupyter notebook notebooks/
   ```

3. **Move working code to `src/` modules**

4. **Test with `main.py`**
   ```bash
   python src/main.py
   ```

5. **Before committing to Git:**
   - Never commit `.env` (it's in `.gitignore`)
   - Never commit large PDFs (they're in `.gitignore`)
   - Do commit code in `src/`

## Estimated Costs

**Minimal Setup (Free Tier):**
- ChromaDB: Free
- yfinance: Free
- sentence-transformers: Free
- Total: **€0**

**Recommended Setup:**
- OpenAI GPT-4o-mini: ~€5-10 for project
- OpenAI embeddings: ~€2-3
- Alpha Vantage: Free (500 calls/day)
- Total: **€7-13** for entire 8-9 week project

## Ready to Start!

You're all set! Begin with:

```bash
python src/main.py
```

Then move to `notebooks/01_experimentation.ipynb` to start testing components.
