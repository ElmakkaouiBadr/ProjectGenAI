# Quick Start Guide 🚀

Get your EU Financial Advisor AI Agent running in 3 steps!

---

## Step 1: Start Ollama

Open a **separate PowerShell terminal** and start Ollama:

```powershell
ollama serve
```

Keep this terminal running in the background.

**Verify Ollama is working:**
```powershell
# In another terminal
ollama list

# Should show llama3.1
# If not, pull it:
ollama pull llama3.1
```

---

## Step 2: Activate Environment

```powershell
conda activate financial_advisor
cd C:\Gen_AI_project\eu_financial_advisor
```

---

## Step 3: Run the Agent

### Option A: Interactive Chat (Recommended)

```powershell
python src/main.py
```

Then ask questions like:
- "What are popular EU ETFs?"
- "I'm 30 years old. What risk profile should I have?"
- "Calculate €500/month for 30 years at 7% return"
- "I want to retire at 65 with €40,000/year. Help me plan."

Type `exit` to quit.

---

### Option B: Check System Status

```powershell
python src/main.py --status
```

Shows:
- Configuration ✓
- Tools loaded (15 tools) ✓
- RAG database status
- Agent readiness ✓

---

### Option C: Run Test Queries

```powershell
python src/main.py --test
```

Runs 3 sample queries to verify everything works.

---

## Example Session

```
C:\Gen_AI_project\eu_financial_advisor> python src/main.py

================================================================================
EU FINANCIAL ADVISOR AI AGENT
================================================================================

✓ Configuration validated
✓ Using: ollama - llama3.1

⚠️  Make sure Ollama is running:
   Run: ollama serve
   Check: ollama list

Starting agent...

================================================================================
EU FINANCIAL ADVISOR - Interactive Chat
================================================================================

Welcome! I'm your EU Financial Advisor AI.
I can help with:
  - Investment planning and portfolio allocation
  - Retirement planning and calculations
  - ETF recommendations and comparisons
  - Financial research and historical data

Type 'exit' or 'quit' to end the conversation.
================================================================================


You: What are some popular EU ETFs?

Agent: Based on the information I have, here are some popular EU-domiciled ETFs:

**Global Equity (All-World):**
1. VWCE.DE - Vanguard FTSE All-World UCITS ETF (Accumulating)
   - Covers ~3,700 stocks from developed + emerging markets
   - Expense ratio: 0.22%
   - Reinvests dividends automatically

2. IWDA.AS - iShares Core MSCI World UCITS ETF
   - ~1,500 stocks from developed markets
   - Expense ratio: 0.20%

**European Markets:**
3. VEUR.AS - Vanguard European Stock Index Fund
   - ~1,300 European stocks
   - Expense ratio: 0.10%

[Source: Popular EU ETF recommendations]

These are all UCITS-compliant, offering investor protection under EU regulations.

You: I'm 30 and can invest €500/month. What should I do?

Agent: [Agent will assess risk, recommend allocation, calculate projections...]

```

---

## Tips

### 💡 Best Practices:

1. **Ask Natural Questions**
   - Don't overthink it
   - Speak like you're talking to an advisor
   - Agent understands context

2. **Multi-Step Questions Work**
   - "I'm X years old, have Y to invest, want Z outcome"
   - Agent will break it down and use multiple tools

3. **Ask Follow-ups**
   - Agent remembers conversation
   - Refine recommendations
   - Ask "why?"

4. **Request Specifics**
   - "Show me calculations"
   - "Compare these ETFs"
   - "Explain your reasoning"

---

### ⚡ Performance Tips:

- **First query is slow** (30-60 sec) - Ollama loading model
- **Subsequent queries faster** (10-30 sec)
- **GPU makes it much faster** (2-10 sec) if you have one
- **Be patient** - Quality takes time on CPU

---

### 🔧 Troubleshooting:

**Problem:** "Connection refused"
```powershell
# Solution: Start Ollama
ollama serve
```

**Problem:** "Model not found"
```powershell
# Solution: Pull the model
ollama pull llama3.1
```

**Problem:** Slow responses
- **Normal on CPU** - First response always slow
- Try smaller model: `ollama pull llama3.1:8b`
- Consider GPU if available

---

## What Works RIGHT NOW (Without PDFs)

✅ **Investment Planning**
- Risk assessment
- Portfolio allocation (60/40, etc.)
- Compound interest calculations
- Retirement planning

✅ **ETF Research**
- Popular EU ETFs
- Current prices (needs internet)
- ETF comparisons
- Expense ratios

✅ **Financial Calculations**
- Future value projections
- Monthly investment goals
- Retirement needs (4% rule)
- Emergency fund sizing

✅ **Historical Data**
- Hardcoded historical returns
- Standard allocation frameworks
- Established financial principles

---

## What Gets BETTER With PDFs

⚠️ **Research Citations**
- Currently: Uses fallback data
- With PDFs: Actual research findings
- Add PDFs to: `data/research/`
- Process with: `python src/rag/preprocess.py`

---

## Sample Questions to Try

### Beginner:
- "What is a good emergency fund size for €2,000 monthly expenses?"
- "What are the most popular EU ETFs?"
- "What's the difference between VWCE.DE and IWDA.AS?"

### Intermediate:
- "I'm 28, save €500/month, moderate risk. Create an investment plan."
- "Compare conservative vs aggressive portfolios for me."
- "How much will €10,000 grow to in 30 years at 7%?"

### Advanced:
- "I'm 35, want to retire at 65 with €40k/year. How much do I need and what's my monthly savings target?"
- "Create a complete investment strategy for a 30-year-old with €20k and €600/month savings."
- "What geographic allocation should I use for a global portfolio?"

---

## Current System Status

✅ **Phase 1 Complete** - RAG Pipeline
✅ **Phase 2 Complete** - 15 Tool Functions
✅ **Phase 3 Complete** - Main Agent

🎉 **FULLY FUNCTIONAL!**

---

## Next Steps (Optional)

1. **Add Research Papers**
   - Download 40-50 financial PDFs
   - Put in `data/research/`
   - Run `python src/rag/preprocess.py`
   - Get research-backed answers

2. **Explore All Features**
   - Try different questions
   - Test all tools
   - See what it can do

3. **Read Full Documentation**
   - `PHASE3_COMPLETE.md` - Detailed guide
   - `README.md` - Project overview
   - `RAG_USAGE_GUIDE.md` - How to add PDFs

---

## Need Help?

**Check System Status:**
```powershell
python src/main.py --status
```

**Run Tests:**
```powershell
python src/main.py --test
```

**Test Individual Tools:**
```powershell
python src/tools/calculations.py
python src/tools/allocation.py
python src/tools/financial_data.py
```

---

## 🎉 You're Ready!

Start chatting with your AI Financial Advisor:

```powershell
python src/main.py
```

**Have fun and invest wisely!** 💰📈
