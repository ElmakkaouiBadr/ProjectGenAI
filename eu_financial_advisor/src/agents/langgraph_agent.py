"""
LangGraph-based Financial Advisor Agent

Uses LangGraph for more robust agent orchestration with llama3.1.
LangGraph provides better error handling and tool execution than ReAct agents.
"""

import sys
from pathlib import Path
from typing import Dict, List, TypedDict, Annotated
import json

project_root = Path(__file__).parent.parent.parent
sys.path.insert(0, str(project_root))

from langchain_community.llms import Ollama
from langchain.tools import BaseTool
from langgraph.graph import StateGraph, END
from langgraph.prebuilt import ToolExecutor, ToolInvocation

from config.config import (
    LLM_MODEL,
    OLLAMA_BASE_URL,
    TEMPERATURE,
    AGENT_SYSTEM_PROMPT
)

# Import all tools
from src.tools.calculations import (
    calculate_future_value,
    calculate_monthly_investment_goal,
    calculate_retirement_needs,
    calculate_emergency_fund
)
from src.tools.allocation import (
    assess_risk_profile,
    get_allocation_strategy,
    get_geographic_allocation
)
from src.tools.financial_data import (
    fetch_current_price,
    get_etf_info,
    compare_etfs,
    get_popular_eu_etfs,
    search_etf_by_name
)
from src.tools.research_tools import (
    retrieve_research,
    get_historical_returns,
    find_research_on_topic
)

from src.utils.logger import get_logger

logger = get_logger(__name__)


class AgentState(TypedDict):
    """State of the agent workflow."""
    input: str
    chat_history: str
    agent_outcome: dict
    intermediate_steps: List[tuple]
    tool_results: Dict[str, str]
    final_output: str


class LangGraphFinancialAdvisor:
    """
    Financial advisor using LangGraph for robust tool orchestration.
    """

    def __init__(self, verbose: bool = False):
        logger.info("Initializing LangGraph Financial Advisor")

        self.verbose = verbose

        # Initialize LLM
        self.llm = Ollama(
            model=LLM_MODEL,
            base_url=OLLAMA_BASE_URL,
            temperature=TEMPERATURE
        )

        # Initialize tools
        self.tools = self._initialize_tools()
        self.tool_executor = ToolExecutor(self.tools)

        # Create workflow graph
        self.workflow = self._create_workflow()
        self.app = self.workflow.compile()

        logger.info(f"LangGraph agent initialized with {len(self.tools)} tools")

    def _initialize_tools(self) -> List[BaseTool]:
        """Initialize all tools."""
        return [
            # Calculation tools
            calculate_future_value,
            calculate_monthly_investment_goal,
            calculate_retirement_needs,
            calculate_emergency_fund,
            # Allocation tools
            assess_risk_profile,
            get_allocation_strategy,
            get_geographic_allocation,
            # Financial data tools
            fetch_current_price,
            get_etf_info,
            compare_etfs,
            get_popular_eu_etfs,
            search_etf_by_name,
            # Research tools
            retrieve_research,
            get_historical_returns,
            find_research_on_topic
        ]

    def _should_use_tool(self, state: AgentState) -> str:
        """Decide if we should use tools based on keywords."""
        user_input = state["input"].lower()

        # Simple keyword-based decision (more reliable than LLM parsing)
        tool_keywords = {
            "retrieve_research": ["research", "study", "etf", "invest", "stock", "bond"],
            "get_popular_eu_etfs": ["popular", "etf"],
            "assess_risk_profile": ["risk", "profile", "age", "allocation"],
            "search_etf_by_name": ["vwce", "iwda", "eunl", "vusa"]
        }

        # Check if any tool should be triggered
        for tool_name, keywords in tool_keywords.items():
            if any(keyword in user_input for keyword in keywords):
                return "use_tools"

        return "generate_response"

    def _execute_tools(self, state: AgentState) -> AgentState:
        """Execute relevant tools based on input."""
        logger.info("Executing tools...")

        user_input = state["input"].lower()
        tool_results = {}
        intermediate_steps = []

        # ALWAYS get popular ETFs for EU investment questions
        if any(kw in user_input for kw in ["etf", "invest", "retirement", "portfolio"]):
            try:
                logger.info("Executing get_popular_eu_etfs")
                result = get_popular_eu_etfs.invoke("")
                tool_results["popular_eu_etfs"] = str(result)
                intermediate_steps.append(("get_popular_eu_etfs", result))
            except Exception as e:
                logger.warning(f"ETF lookup failed: {e}")

        # Risk assessment and allocation for retirement/investment planning
        if any(kw in user_input for kw in ["retire", "invest", "age", "allocation", "portfolio", "strategy"]):
            try:
                logger.info("Executing assess_risk_profile and get_allocation_strategy")
                # Extract age or use default
                import re
                age_match = re.search(r'\b(\d{2})\s*(?:years?\s+old|yr)', user_input)
                age = int(age_match.group(1)) if age_match else 30

                # Calculate investment horizon (assume retirement at 67)
                investment_horizon = max(67 - age, 10)

                risk_input = f'{{"age": {age}, "investment_horizon": {investment_horizon}, "risk_comfort": "moderate", "financial_situation": "stable"}}'

                # Risk profile
                result = assess_risk_profile.invoke(risk_input)
                tool_results["risk_profile"] = str(result)
                intermediate_steps.append(("assess_risk_profile", result))

                # Allocation strategy
                alloc_result = get_allocation_strategy.invoke(risk_input)
                tool_results["allocation_strategy"] = str(alloc_result)
                intermediate_steps.append(("get_allocation_strategy", alloc_result))

                # Geographic allocation for EU focus
                geo_result = get_geographic_allocation.invoke(risk_input)
                tool_results["geographic_allocation"] = str(geo_result)
                intermediate_steps.append(("get_geographic_allocation", geo_result))
            except Exception as e:
                logger.warning(f"Risk/allocation assessment failed: {e}")

        # Research tool (RAG) - but be more selective
        if any(kw in user_input for kw in ["research", "study", "return", "performance", "history"]):
            try:
                logger.info("Executing retrieve_research")
                result = retrieve_research.invoke(state["input"])
                # Only use if relevant - check if it mentions EU/Europe/ETF
                if any(term in str(result).lower() for term in ["eu", "europe", "etf", "vwce", "iwda"]):
                    tool_results["research"] = str(result)[:800]
                    intermediate_steps.append(("retrieve_research", result))
                else:
                    logger.info("Research not relevant, skipping")
            except Exception as e:
                logger.warning(f"Research retrieval failed: {e}")

        state["tool_results"] = tool_results
        state["intermediate_steps"] = intermediate_steps

        return state

    def _generate_response(self, state: AgentState) -> AgentState:
        """Generate final response using LLM with tool results."""
        logger.info("Generating response...")

        # Build prompt with tool results
        prompt_parts = [AGENT_SYSTEM_PROMPT, "\n\n"]

        if state.get("tool_results"):
            prompt_parts.append("=== TOOL RESULTS (Use ONLY this data - do NOT make up ETF tickers) ===\n")
            for key, value in state["tool_results"].items():
                prompt_parts.append(f"\n{key.upper()}:\n{value}\n")
            prompt_parts.append("\n=== END TOOL RESULTS ===\n\n")
            prompt_parts.append("IMPORTANT INSTRUCTIONS:\n")
            prompt_parts.append("1. Use ONLY the ETF tickers mentioned in the tool results above\n")
            prompt_parts.append("2. DO NOT invent or hallucinate ETF tickers\n")
            prompt_parts.append("3. Structure your answer clearly with proper categories (e.g., ETFs vs Stocks vs Bonds)\n")
            prompt_parts.append("4. If the user wants only EU ETFs, recommend ONLY EU-domiciled ETFs like VWCE, IWDA, etc.\n")
            prompt_parts.append("5. Use the allocation_strategy to suggest portfolio percentages\n\n")

        if state.get("chat_history"):
            prompt_parts.append(f"Previous conversation:\n{state['chat_history']}\n\n")

        prompt_parts.append(f"User question: {state['input']}\n\n")
        prompt_parts.append("Provide a clear, structured answer based on the tool results. ")
        prompt_parts.append("Use specific percentages from the allocation strategy. ")
        prompt_parts.append("Include disclaimer: 'This is educational information, not professional financial advice. Consult a qualified advisor.'")

        full_prompt = "".join(prompt_parts)

        try:
            response = self.llm.invoke(full_prompt)
            state["final_output"] = response
        except Exception as e:
            logger.error(f"Response generation failed: {e}")
            state["final_output"] = f"I encountered an error generating the response: {str(e)}"

        return state

    def _create_workflow(self) -> StateGraph:
        """Create the LangGraph workflow."""
        workflow = StateGraph(AgentState)

        # Add nodes
        workflow.add_node("execute_tools", self._execute_tools)
        workflow.add_node("generate_response", self._generate_response)

        # Set entry point
        workflow.set_entry_point("execute_tools")

        # Add edges
        workflow.add_edge("execute_tools", "generate_response")
        workflow.add_edge("generate_response", END)

        return workflow

    def query(self, user_input: str, chat_history: str = "") -> Dict:
        """Process user query."""
        logger.info(f"Processing query: {user_input[:100]}...")

        try:
            # Initialize state
            initial_state = {
                "input": user_input,
                "chat_history": chat_history,
                "agent_outcome": {},
                "intermediate_steps": [],
                "tool_results": {},
                "final_output": ""
            }

            # Run workflow
            result = self.app.invoke(initial_state)

            logger.info("Query processed successfully")

            return {
                "output": result.get("final_output", "No response generated"),
                "intermediate_steps": result.get("intermediate_steps", []),
                "success": True
            }

        except Exception as e:
            logger.error(f"Error processing query: {e}")
            return {
                "output": f"I encountered an error: {str(e)}",
                "intermediate_steps": [],
                "success": False,
                "error": str(e)
            }

    def chat(self):
        """Start interactive chat."""
        print("\n" + "="*80)
        print("EU FINANCIAL ADVISOR - LangGraph Mode")
        print("="*80)
        print("\nType 'exit' or 'quit' to end.\n")
        print("="*80 + "\n")

        chat_history = ""

        while True:
            try:
                user_input = input("\nYou: ").strip()
            except (KeyboardInterrupt, EOFError):
                print("\n\nGoodbye!")
                break

            if user_input.lower() in ['exit', 'quit', 'bye', 'goodbye']:
                print("\nGoodbye!")
                break

            if not user_input:
                continue

            print("\nAgent: ", end="", flush=True)
            result = self.query(user_input, chat_history)
            print(result["output"])

            chat_history += f"\nHuman: {user_input}\nAssistant: {result['output']}\n"


if __name__ == "__main__":
    agent = LangGraphFinancialAdvisor(verbose=True)
    agent.chat()
