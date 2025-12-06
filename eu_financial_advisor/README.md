# EU Financial Advisor AI Agent

An AI agent that provides personalized EU-focused financial advice by synthesizing existing research and executing financial planning actions. **This agent does NOT perform statistical analysis** - it retrieves and combines findings from authoritative financial research sources.

---

## 🎯 Project Mission

Build a LangChain-based AI agent that:
1. **Retrieves** financial research using RAG (Retrieval-Augmented Generation)
2. **Synthesizes** findings from multiple authoritative sources
3. **Executes** financial planning actions (comparing options, generating recommendations, calculating projections)
4. **Cites** every recommendation with proper source attribution

**Key Principle**: The agent combines existing research data and performs actions - it does NOT run statistical models, Monte Carlo simulations, or perform novel analysis.

---

## 🏗️ System Architecture

```
User Query
    ↓
LangChain Agent (GPT-4o or Claude)
    ↓
[Decides which tools to use]
    ↓
Tools/Functions:
    - retrieve_research() → ChromaDB RAG system
    - get_historical_returns() → Data from research papers
    - get_allocation_strategy() → Established frameworks from literature
    - fetch_current_prices() → yfinance API
    - compare_options() → Uses retrieved data
    - calculate_future_value() → Simple compound interest formula
    ↓
Agent Synthesizes Results
    ↓
Response with Citations to Sources
```

---

## 📁 Project Structure

```
eu_financial_advisor/
├── config/
│   └── config.py                    # Centralized configuration, env vars, paths
│
├── data/
│   ├── research/                    # PDF research papers (USER ADDS 40-50 PDFs HERE)
│   ├── processed/                   # Processed/chunked documents (auto-generated)
│   └── chroma_db/                   # ChromaDB vector database (auto-generated)
│
├── src/
│   ├── main.py                      # Main entry point - runs the agent
│   │
│   ├── agents/
│   │   ├── __init__.py
│   │   └── financial_advisor.py    # TO BUILD: Main LangChain agent with tools
│   │
│   ├── tools/
│   │   ├── __init__.py
│   │   ├── research_tools.py       # TO BUILD: RAG query functions
│   │   ├── financial_data.py       # TO BUILD: yfinance API wrapper
│   │   ├── allocation.py           # TO BUILD: Risk profiling & allocation strategies
│   │   └── calculations.py         # TO BUILD: Simple financial calculations
│   │
│   ├── rag/
│   │   ├── __init__.py
│   │   ├── preprocess.py           # TO BUILD: PDF→chunks→embeddings pipeline
│   │   ├── vector_store.py         # TO BUILD: ChromaDB interface
│   │   └── retriever.py            # TO BUILD: Query optimization & filtering
│   │
│   └── utils/
│       ├── __init__.py
│       ├── logger.py               # TO BUILD: Logging utilities
│       └── helpers.py              # TO BUILD: Helper functions
│
├── notebooks/
│   └── 01_experimentation.ipynb    # Testing notebook with 5 working examples
│
├── tests/
│   └── __init__.py
│
├── .env.example                     # Template for environment variables
├── .gitignore                       # Git ignore rules
├── requirements.txt                 # Python dependencies
├── SETUP.md                         # Detailed setup instructions
└── README.md                        # This file
```

---

## 🚀 Quick Start for Claude Code

### 1. Current Status

**✅ Already Set Up:**
- Complete folder structure
- Configuration system (`config/config.py`)
- All dependencies listed (`requirements.txt`)
- Main entry point skeleton (`src/main.py`)
- Testing notebook with examples
- Documentation

**🚧 Needs to Be Built (Your Work):**
- RAG pipeline (3 files in `src/rag/`)
- Tool functions (4 files in `src/tools/`)
- Main agent (`src/agents/financial_advisor.py`)
- UI (optional Streamlit app)

### 2. Environment Setup

```bash
# Activate virtual environment (assume it exists)
source venv/bin/activate  # Mac/Linux
# OR: venv\Scripts\activate  # Windows

# Install/update dependencies
pip install -r requirements.txt
```

### 3. Configuration

```bash
# Environment variables are in .env file
# Key variables:
OPENAI_API_KEY=sk-proj-...              # Required: LLM API key
ANTHROPIC_API_KEY=sk-ant-...            # Alternative to OpenAI
LLM_MODEL=gpt-4o-mini                   # or claude-sonnet-4-5-20250929
EMBEDDING_MODEL=text-embedding-3-small  # or all-MiniLM-L6-v2 (free)
CHROMA_DB_PATH=./data/chroma_db
```

All config is centralized in `config/config.py` - uses `python-dotenv` to load `.env` file.

---

## 🔧 Tech Stack

| Component | Technology | Why |
|-----------|------------|-----|
| **Agent Framework** | LangChain | Most mature, 600+ integrations, excellent docs |
| **Vector DB** | ChromaDB | Free, local, perfect for <100K docs, easy setup |
| **LLM** | GPT-4o-mini or Claude Sonnet 4 | Cost-effective, excellent reasoning |
| **Embeddings** | OpenAI text-embedding-3-small | Good quality/cost, or sentence-transformers (free) |
| **Financial Data** | yfinance | Free, no API key, EU market support |
| **Doc Processing** | pypdf, langchain.text_splitter | Standard PDF processing |
| **UI (optional)** | Streamlit or Gradio | Quick prototyping |

---

## 📋 Development Roadmap

### Phase 1: RAG Pipeline (Week 2-3)
**Goal**: Process research papers and enable semantic search

**Files to create:**

1. **`src/rag/preprocess.py`**
```python
# Functions needed:
def load_pdfs(directory_path: str) -> List[Document]:
    """Load all PDFs from research directory"""
    
def chunk_documents(documents: List[Document], chunk_size: int, overlap: int) -> List[Document]:
    """Split documents into chunks using RecursiveCharacterTextSplitter"""
    
def create_embeddings_and_store(chunks: List[Document], collection_name: str):
    """Create embeddings and store in ChromaDB"""
    
def main():
    """Main pipeline: load → chunk → embed → store"""
```

2. **`src/rag/vector_store.py`**
```python
# Functions needed:
class ChromaDBManager:
    def __init__(self, persist_directory: str, collection_name: str):
        """Initialize ChromaDB client and collection"""
        
    def add_documents(self, documents: List[str], metadatas: List[dict], ids: List[str]):
        """Add documents to vector store"""
        
    def query(self, query_text: str, n_results: int = 5, filter: dict = None) -> dict:
        """Query vector store for relevant documents"""
        
    def get_collection_stats(self) -> dict:
        """Return collection statistics (count, etc.)"""
```

3. **`src/rag/retriever.py`**
```python
# Functions needed:
def retrieve_relevant_research(query: str, top_k: int = 5, filters: dict = None) -> List[dict]:
    """High-level retrieval function with query optimization"""
    
def rerank_results(query: str, results: List[dict]) -> List[dict]:
    """Optional: Rerank results for better relevance"""
```

**Testing**: Use `notebooks/01_experimentation.ipynb` to test each function

---

### Phase 2: Tool Functions (Week 4-5)
**Goal**: Create tools that the agent can call

1. **`src/tools/research_tools.py`**
```python
from langchain.tools import tool

@tool
def retrieve_research(query: str) -> str:
    """
    Searches financial research database for relevant papers.
    Returns documents with citations (author, year, title).
    
    Args:
        query: Search query (e.g., "portfolio allocation moderate risk")
    
    Returns:
        Formatted string with research findings and citations
    """
    # Implementation:
    # 1. Call retriever.retrieve_relevant_research()
    # 2. Format results with proper citations
    # 3. Return as structured string

@tool
def get_historical_returns(asset_class: str, region: str = "EU") -> str:
    """
    Retrieves historical return data from research papers.
    NOT computed by agent - extracted from existing studies.
    
    Args:
        asset_class: Type of asset (e.g., "equities", "bonds", "real_estate")
        region: Geographic region (default: "EU")
    
    Returns:
        Historical performance data with source citations
    """
    # Implementation:
    # 1. Query research database for historical performance studies
    # 2. Extract structured data (avg return, volatility, time period)
    # 3. Return with proper source attribution
```

2. **`src/tools/financial_data.py`**
```python
from langchain.tools import tool
import yfinance as yf

@tool
def fetch_current_price(ticker: str) -> str:
    """
    Gets current price for EU stock or ETF.
    
    Args:
        ticker: Stock ticker (e.g., "VWCE.DE" for Vanguard All-World EU)
    
    Returns:
        Current price and basic info
    """

@tool
def get_etf_info(ticker: str) -> str:
    """
    Gets detailed ETF information using yfinance.
    
    Returns:
        Name, expense ratio, holdings, performance
    """
```

3. **`src/tools/allocation.py`**
```python
@tool
def get_allocation_strategy(risk_profile: str) -> str:
    """
    Returns established allocation strategy from financial literature.
    
    Args:
        risk_profile: "conservative", "moderate", or "aggressive"
    
    Returns:
        Allocation percentages with source citations
    """
    # Implementation:
    # Hardcoded strategies from financial planning frameworks:
    strategies = {
        "conservative": {
            "bonds": 0.70,
            "equities": 0.30,
            "source": "Modern Portfolio Theory (Markowitz, 1952)"
        },
        "moderate": {
            "bonds": 0.40,
            "equities": 0.60,
            "source": "Traditional 60/40 Portfolio"
        },
        "aggressive": {
            "bonds": 0.20,
            "equities": 0.80,
            "source": "Growth-Oriented Allocation Framework"
        }
    }

@tool
def assess_risk_profile(age: int, investment_horizon: int, loss_comfort: str) -> str:
    """
    Maps user inputs to risk profile using established frameworks.
    
    Returns:
        Risk profile ("conservative", "moderate", "aggressive") with reasoning
    """
```

4. **`src/tools/calculations.py`**
```python
@tool
def calculate_future_value(principal: float, annual_return: float, years: int) -> str:
    """
    Simple compound interest calculation (NOT statistical analysis).
    
    Formula: FV = PV * (1 + r)^n
    
    This is deterministic math, not statistical modeling.
    """

@tool
def calculate_monthly_investment_goal(target_amount: float, years: int, expected_return: float) -> str:
    """
    Calculates required monthly investment to reach goal.
    Uses future value of annuity formula.
    """
```

---

### Phase 3: Main Agent (Week 6)
**Goal**: Connect all tools with LangChain agent

**File to create: `src/agents/financial_advisor.py`**

```python
from langchain.agents import create_openai_functions_agent, AgentExecutor
from langchain_openai import ChatOpenAI
from langchain.prompts import ChatPromptTemplate, MessagesPlaceholder
from config.config import OPENAI_API_KEY, LLM_MODEL, AGENT_SYSTEM_PROMPT

# Import all tools
from src.tools.research_tools import retrieve_research, get_historical_returns
from src.tools.financial_data import fetch_current_price, get_etf_info
from src.tools.allocation import get_allocation_strategy, assess_risk_profile
from src.tools.calculations import calculate_future_value, calculate_monthly_investment_goal

class FinancialAdvisorAgent:
    """
    Main AI agent that provides financial advice by:
    1. Using RAG to retrieve research
    2. Calling tools to get data
    3. Synthesizing findings
    4. Citing sources
    """
    
    def __init__(self):
        # Initialize LLM
        self.llm = ChatOpenAI(
            model=LLM_MODEL,
            temperature=0.2,
            api_key=OPENAI_API_KEY
        )
        
        # Define tools
        self.tools = [
            retrieve_research,
            get_historical_returns,
            fetch_current_price,
            get_etf_info,
            get_allocation_strategy,
            assess_risk_profile,
            calculate_future_value,
            calculate_monthly_investment_goal
        ]
        
        # Create prompt
        self.prompt = ChatPromptTemplate.from_messages([
            ("system", AGENT_SYSTEM_PROMPT),
            ("user", "{input}"),
            MessagesPlaceholder(variable_name="agent_scratchpad")
        ])
        
        # Create agent
        self.agent = create_openai_functions_agent(
            llm=self.llm,
            tools=self.tools,
            prompt=self.prompt
        )
        
        # Create executor
        self.agent_executor = AgentExecutor(
            agent=self.agent,
            tools=self.tools,
            verbose=True,
            max_iterations=10,
            return_intermediate_steps=True
        )
    
    def query(self, user_input: str) -> dict:
        """
        Process user query and return response with citations.
        
        Args:
            user_input: User's question or request
            
        Returns:
            dict with 'output' and 'intermediate_steps'
        """
        return self.agent_executor.invoke({"input": user_input})
```

---

### Phase 4: UI (Week 7 - Optional)

**Create: `src/app.py`** (Streamlit interface)

```python
import streamlit as st
from src.agents.financial_advisor import FinancialAdvisorAgent

st.title("🇪🇺 EU Financial Advisor AI Agent")
st.caption("AI-powered financial guidance based on research synthesis")

# Initialize agent
if 'agent' not in st.session_state:
    st.session_state.agent = FinancialAdvisorAgent()

# Chat interface
user_input = st.text_input("Ask me about investing in the EU...")

if user_input:
    with st.spinner("Thinking..."):
        response = st.session_state.agent.query(user_input)
    
    st.write("**Response:**")
    st.write(response['output'])
    
    with st.expander("View sources and reasoning"):
        st.write(response['intermediate_steps'])
```

---

## 🎯 Critical Implementation Rules

### ✅ DO:
1. **Use tools for data retrieval** - Every data point should come from a tool call
2. **Cite sources** - Every claim must reference the original research
3. **Synthesize findings** - Combine information from multiple sources
4. **Use simple formulas** - Compound interest, FV calculations are fine
5. **Query the RAG system** - Retrieve existing research and analyses

### ❌ DON'T:
1. **Perform statistical analysis** - No Monte Carlo, no regression, no correlation analysis
2. **Generate new models** - Don't create statistical models
3. **Make uncited claims** - Every recommendation needs a source
4. **Ignore tool results** - Always use retrieved data
5. **Skip validation** - Check that tools return expected data

---

## 🧪 Testing Strategy

### Unit Tests (in `tests/` folder)

```python
# tests/test_rag.py
def test_vector_store_initialization():
    """Test ChromaDB initializes correctly"""

def test_document_chunking():
    """Test documents split properly"""

def test_retrieval():
    """Test relevant documents are retrieved"""

# tests/test_tools.py
def test_retrieve_research():
    """Test research retrieval tool"""

def test_allocation_strategy():
    """Test strategy mapping"""

def test_future_value_calculation():
    """Test compound interest formula"""

# tests/test_agent.py
def test_agent_initialization():
    """Test agent loads with all tools"""

def test_simple_query():
    """Test agent handles basic query"""
```

### Integration Testing

Use `notebooks/01_experimentation.ipynb` to:
1. Test each component individually
2. Test tool functions with real data
3. Test agent end-to-end with sample queries

---

## 📊 Example User Flows

### Example 1: Simple Query
```
User: "I'm 28 and save €500/month. What should I invest in?"

Agent Process:
1. assess_risk_profile(age=28, horizon=long) → "moderate"
2. get_allocation_strategy("moderate") → "60/40 portfolio"
3. retrieve_research("EU ETF recommendations") → Research papers
4. get_etf_info("VWCE.DE") → Vanguard All-World info
5. calculate_future_value(500*12, 0.065, 37) → €675k projection

Response: "Based on your age (28) and long investment horizon, research 
suggests a moderate allocation of 60% equities and 40% bonds [Source: 
Traditional 60/40 Portfolio]. Historical EU market data shows... 
[Source: Vanguard EU Study 2024]. Recommended ETF: VWCE.DE..."
```

### Example 2: Research Query
```
User: "What does research say about diversification benefits?"

Agent Process:
1. retrieve_research("diversification benefits portfolio") 
   → Multiple academic papers
2. Synthesize key findings from 3-5 sources
3. Format with proper citations

Response: "Research consistently shows diversification reduces portfolio 
risk without sacrificing returns. Modern Portfolio Theory (Markowitz, 1952) 
demonstrates... [detailed synthesis with multiple citations]"
```

---

## 🔍 Data Sources

### Research Corpus (40-50 PDFs in `data/research/`)

**Academic Papers:**
- Modern Portfolio Theory papers
- EU market performance studies
- Asset allocation research

**Institutional Research:**
- Vanguard research papers (vanguard.com/research)
- BlackRock insights (blackrock.com/insights)
- ECB reports (ecb.europa.eu)

**Regulatory:**
- MiFID II guidelines
- ESMA investor protection docs

**Where to find:**
- SSRN.com (free academic finance papers)
- Google Scholar
- arXiv.org (finance section)
- Official EU financial regulator sites

---

## 🛠️ Development Workflow

### For Each New Feature:

1. **Prototype in Notebook**
   ```bash
   jupyter notebook notebooks/01_experimentation.ipynb
   ```
   Test the concept, iterate quickly

2. **Implement in Source**
   Move working code to appropriate `src/` file

3. **Write Tests**
   Add test to `tests/` folder

4. **Test Integration**
   Run `python src/main.py` to test end-to-end

5. **Document**
   Add docstrings, update README if needed

---

## 📝 Code Style Guidelines

- **Functions**: Clear docstrings with Args and Returns
- **Tools**: Use `@tool` decorator, descriptive names
- **Error Handling**: Try/except with helpful error messages
- **Logging**: Use `config.config` logging settings
- **Type Hints**: Use type hints for all functions
- **Citations**: Always include source attribution in returns

---

## 🚨 Common Pitfalls to Avoid

1. **Don't hard-code paths** - Use `config.config` for all paths
2. **Don't skip error handling** - Tools should handle API failures gracefully
3. **Don't forget citations** - Every data point needs a source
4. **Don't perform statistical analysis** - Retrieve existing analyses instead
5. **Don't ignore the notebook** - Test components there first
6. **Don't commit `.env`** - Already in `.gitignore`
7. **Don't commit PDFs** - Already in `.gitignore`

---

## 📞 Key Files for Reference

- **Configuration**: `config/config.py` - All settings
- **System Prompt**: `config/config.py` (AGENT_SYSTEM_PROMPT variable)
- **Dependencies**: `requirements.txt`
- **Examples**: `notebooks/01_experimentation.ipynb`
- **Documentation**: `SETUP.md`, `PROJECT_STRUCTURE.md`

---

## 🎓 For Claude Code Agent

**You are an AI coding assistant helping to build this project.**

**Current Phase**: RAG Pipeline Development (Phase 1)

**Your Tasks**:
1. Understand the architecture (this README)
2. Start with `src/rag/preprocess.py` - build PDF processing pipeline
3. Then `src/rag/vector_store.py` - create ChromaDB interface
4. Then `src/rag/retriever.py` - build query system
5. Test each component in the notebook

**Context You Have**:
- Project structure is complete
- Config system is ready
- Requirements are installed
- Need to build the actual functionality

**Key Constraints**:
- Agent must NOT perform statistical analysis
- Agent must ALWAYS retrieve and cite existing research
- All tools should return data with source attribution
- Use LangChain's tool decorator for all tool functions

**When Writing Code**:
1. Check `config/config.py` for settings (don't hard-code)
2. Add comprehensive docstrings
3. Include error handling
4. Test in notebook before committing
5. Follow the architecture in this README

**Questions to Ask User**:
- Which LLM API key do they have? (OpenAI or Anthropic)
- Do they want to start with RAG pipeline or tool functions?
- Do they have research PDFs ready to process?

---

## ✅ Success Criteria

### Phase 1 (RAG) Complete When:
- [ ] PDFs can be loaded and chunked
- [ ] Documents stored in ChromaDB
- [ ] Queries return relevant research
- [ ] Citations include source metadata
- [ ] Tested in notebook

### Phase 2 (Tools) Complete When:
- [ ] All 8 tool functions implemented
- [ ] Tools return properly formatted data
- [ ] Tools include source citations
- [ ] Each tool tested individually
- [ ] Tools handle errors gracefully

### Phase 3 (Agent) Complete When:
- [ ] Agent initializes with all tools
- [ ] Agent responds to user queries
- [ ] Agent uses multiple tools per query
- [ ] Responses include citations
- [ ] Agent doesn't perform statistical analysis

### Phase 4 (UI) Complete When:
- [ ] Streamlit app runs
- [ ] Chat interface works
- [ ] Sources are displayed
- [ ] User testing successful

---

## 💡 Tips for Success

1. **Start Small**: Test each function individually before integration
2. **Use the Notebook**: Prototype everything in Jupyter first
3. **Follow the Architecture**: Don't deviate from the plan
4. **Read Existing Code**: Check `config/config.py` to see how config works
5. **Test Often**: Run `python src/main.py` frequently
6. **Document as You Go**: Write docstrings immediately
7. **Ask for Clarification**: If architecture is unclear, ask

---

**Ready to start coding! Begin with Phase 1: RAG Pipeline** 🚀

Next file to create: `src/rag/preprocess.py`
