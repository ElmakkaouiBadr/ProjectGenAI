"""
Gradio Web Interface for EU Financial Advisor

A user-friendly web interface for interacting with the AI financial advisor.
"""

import sys
from pathlib import Path
from datetime import datetime
import json

# Add project root to path
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))

import gradio as gr
from src.agents.langgraph_agent import LangGraphFinancialAdvisor
from src.utils.logger import get_logger

logger = get_logger(__name__)

# Initialize the agent globally (loaded once when app starts)
agent = None


def initialize_agent():
    """Initialize the agent on startup."""
    global agent
    if agent is None:
        logger.info("Initializing LangGraph Financial Advisor Agent for Gradio UI")
        agent = LangGraphFinancialAdvisor(verbose=False)
        logger.info("Agent initialized successfully")
    return agent


def process_message_stream(message: str, chat_history: list, disclaimer_accepted: bool):
    """
    Process user message and stream response with generator.

    Args:
        message: User's input message
        chat_history: List of [user_msg, bot_msg] pairs
        disclaimer_accepted: Whether user has accepted the disclaimer

    Yields:
        Updated chat history with streaming response
    """
    if not message.strip():
        yield "", chat_history
        return

    # Check if disclaimer is accepted
    if not disclaimer_accepted:
        chat_history.append([message, "⚠️ Please accept the disclaimer at the bottom of the page before using the advisor."])
        yield "", chat_history
        return

    try:
        # Initialize agent if needed
        current_agent = initialize_agent()

        # Build chat history string for context
        history_str = ""
        for user_msg, bot_msg in chat_history:
            history_str += f"Human: {user_msg}\nAssistant: {bot_msg}\n"

        # Add user message immediately
        chat_history.append([message, "Thinking..."])
        yield "", chat_history

        # Process the query
        result = current_agent.query(message, chat_history=history_str)

        # Get the response
        response = result.get("output", "I couldn't generate a response.")

        # Add tool usage info if available
        if result.get("intermediate_steps"):
            tool_count = len(result["intermediate_steps"])
            tool_names = [step[0] for step in result["intermediate_steps"]]
            response += f"\n\n📊 *Used {tool_count} tool(s): {', '.join(tool_names)}*"

        # Update with full response (no word-by-word streaming to preserve markdown)
        chat_history[-1] = [message, response]
        yield "", chat_history

    except Exception as e:
        logger.error(f"Error processing message: {e}")
        error_msg = f"I encountered an error: {str(e)}"
        if chat_history and chat_history[-1][0] == message:
            chat_history[-1] = [message, error_msg]
        else:
            chat_history.append([message, error_msg])
        yield "", chat_history


def export_chat(chat_history: list) -> str:
    """
    Export chat history as a formatted text file.

    Args:
        chat_history: List of [user_msg, bot_msg] pairs

    Returns:
        Path to the exported file
    """
    if not chat_history:
        return None

    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    filename = f"financial_advice_{timestamp}.txt"
    filepath = Path(project_root) / filename

    with open(filepath, "w", encoding="utf-8") as f:
        f.write("=" * 80 + "\n")
        f.write("EU Financial Advisor - Chat Export\n")
        f.write(f"Exported: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
        f.write("=" * 80 + "\n\n")
        f.write("DISCLAIMER: This is AI-generated educational content, not professional financial advice.\n")
        f.write("Always consult with a qualified financial advisor before making investment decisions.\n")
        f.write("=" * 80 + "\n\n")

        for i, (user_msg, bot_msg) in enumerate(chat_history, 1):
            f.write(f"Question {i}:\n{user_msg}\n\n")
            f.write(f"Answer {i}:\n{bot_msg}\n\n")
            f.write("-" * 80 + "\n\n")

    return str(filepath)


def create_ui():
    """Create and configure the Gradio interface."""

    # Custom CSS for better styling
    custom_css = """
    .gradio-container {
        max-width: 1400px !important;
        margin: auto;
    }
    .header-box {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        padding: 2rem;
        border-radius: 12px;
        color: white;
        margin-bottom: 1.5rem;
        box-shadow: 0 4px 6px rgba(0, 0, 0, 0.1);
    }
    .disclaimer-box {
        background: #fff3cd;
        border: 2px solid #ffc107;
        border-radius: 10px;
        padding: 1.5rem;
        margin: 1.5rem 0;
        box-shadow: 0 2px 4px rgba(0, 0, 0, 0.1);
    }
    .disclaimer-title {
        color: #000000;
        font-size: 1.3rem;
        font-weight: bold;
        margin-bottom: 0.8rem;
    }
    .disclaimer-text {
        color: #000000;
        font-size: 1rem;
        line-height: 1.6;
    }
    .disclaimer-text p, .disclaimer-text li, .disclaimer-text strong {
        color: #000000 !important;
    }
    .example-box {
        background: #d1ecf1;
        border-left: 4px solid #17a2b8;
        padding: 1rem;
        border-radius: 6px;
        margin: 1rem 0;
    }
    .example-box h3 {
        color: #0c5460 !important;
    }
    .example-box li {
        color: #0c5460 !important;
    }
    .features-grid {
        display: grid;
        grid-template-columns: repeat(auto-fit, minmax(250px, 1fr));
        gap: 1rem;
        margin: 1rem 0;
    }
    """

    with gr.Blocks(
        title="EU Financial Advisor AI",
        theme=gr.themes.Soft(
            primary_hue="purple",
            secondary_hue="blue",
            neutral_hue="slate"
        ),
        css=custom_css
    ) as demo:

        gr.HTML(
            """
            <div class="header-box">
                <h1 style="margin: 0; font-size: 2.5rem;">💰 EU Financial Advisor AI</h1>
                <p style="margin-top: 0.5rem; font-size: 1.1rem; opacity: 0.95;">
                    Your intelligent assistant for EU-focused financial planning and investment advice
                </p>
            </div>
            """
        )

        gr.Markdown(
            """
            ### 🎯 What I can help you with:
            """
        )

        gr.HTML(
            """
            <div class="features-grid">
                <div>📊 <b>Investment Planning</b><br>Portfolio allocation and strategies</div>
                <div>🏦 <b>Retirement Planning</b><br>Long-term savings calculations</div>
                <div>📈 <b>ETF Analysis</b><br>Recommendations and comparisons</div>
                <div>🔍 <b>Financial Research</b><br>Historical data and trends</div>
                <div>💡 <b>Risk Assessment</b><br>Strategy recommendations</div>
                <div>💰 <b>Savings Goals</b><br>Budget and timeline planning</div>
            </div>
            """
        )

        # Main chat interface
        chatbot = gr.Chatbot(
            label="Conversation",
            height=450,
            show_label=True,
            bubble_full_width=False
        )

        with gr.Row():
            msg_input = gr.Textbox(
                label="Your Question",
                placeholder="Ask me anything about EU financial planning... (e.g., 'I want to invest €5000 for 3 years')",
                lines=2,
                scale=4
            )
            submit_btn = gr.Button("Send 📤", variant="primary", scale=1, size="lg")

        with gr.Row():
            clear_btn = gr.Button("Clear Chat 🗑️", variant="secondary")
            export_btn = gr.Button("Export Chat 📥", variant="secondary")

        # Hidden component for file download
        download_file = gr.File(label="Download", visible=False)

        gr.HTML(
            """
            <div class="example-box">
                <h3 style="margin-top: 0; color: #0c5460; font-weight: bold;">💭 Example Questions:</h3>
                <ul style="margin-bottom: 0; color: #0c5460;">
                    <li style="color: #0c5460;">"What are some popular EU ETFs I should consider?"</li>
                    <li style="color: #0c5460;">"I'm 30 years old and want to invest for retirement. What should I do?"</li>
                    <li style="color: #0c5460;">"Calculate how much I need to save monthly to reach €50,000 in 5 years"</li>
                    <li style="color: #0c5460;">"Compare VWCE and IWDA ETFs for me"</li>
                    <li style="color: #0c5460;">"What's a good emergency fund amount if I earn €3000/month?"</li>
                </ul>
            </div>
            """
        )

        gr.HTML(
            """
            <div class="disclaimer-box">
                <div class="disclaimer-title">⚠️ IMPORTANT DISCLAIMER</div>
                <div class="disclaimer-text">
                    <p style="color: #000000;"><strong style="color: #000000;">This is an AI-powered educational tool and NOT professional financial advice.</strong></p>
                    <ul style="color: #000000;">
                        <li style="color: #000000;">The information provided is for <strong style="color: #000000;">educational purposes only</strong></li>
                        <li style="color: #000000;">This AI may make mistakes or provide incomplete information</li>
                        <li style="color: #000000;">Investment decisions should be made based on your individual circumstances</li>
                        <li style="color: #000000;">Always consult with a <strong style="color: #000000;">qualified, licensed financial advisor</strong> before making any investment decisions</li>
                        <li style="color: #000000;">Past performance does not guarantee future results</li>
                        <li style="color: #000000;">All investments carry risk, including potential loss of principal</li>
                    </ul>
                    <p style="margin-bottom: 0; color: #000000;"><strong style="color: #000000;">By using this tool, you acknowledge that you understand and accept these terms.</strong></p>
                </div>
            </div>
            """
        )

        disclaimer_checkbox = gr.Checkbox(
            label="I understand and accept that this is an AI tool for educational purposes only, not professional financial advice",
            value=False,
            info="You must accept this disclaimer to use the advisor"
        )

        # Event handlers with streaming support
        msg_input.submit(
            process_message_stream,
            inputs=[msg_input, chatbot, disclaimer_checkbox],
            outputs=[msg_input, chatbot]
        )

        submit_btn.click(
            process_message_stream,
            inputs=[msg_input, chatbot, disclaimer_checkbox],
            outputs=[msg_input, chatbot]
        )

        clear_btn.click(
            lambda: ([], ""),
            outputs=[chatbot, msg_input]
        )

        # Export chat functionality
        def export_and_download(chat_history):
            filepath = export_chat(chat_history)
            if filepath:
                return gr.File(value=filepath, visible=True)
            return gr.File(visible=False)

        export_btn.click(
            export_and_download,
            inputs=[chatbot],
            outputs=[download_file]
        )

    return demo


if __name__ == "__main__":
    logger.info("Starting Gradio UI for EU Financial Advisor")

    # Create and launch the interface
    demo = create_ui()

    # Launch with share=False for local access only
    # Set share=True if you want a public URL
    demo.launch(
        server_name="127.0.0.1",
        server_port=7860,
        share=False,
        inbrowser=True  # Automatically open in browser
    )
