"""
Simple script to initialize the Financial Advisor system
and create sample financial documents directory structure.
"""

import os
from pathlib import Path

def setup_directories():
    """Create necessary directories for the financial advisor."""
    directories = [
        "finance_files",   # PDF documents storage (using Qdrant, no local storage needed)
    ]
    
    for directory in directories:
        path = Path(directory)
        path.mkdir(exist_ok=True)
        print(f"✓ Created directory: {directory}")
    
    # Create a placeholder README in finance_files
    readme_path = Path("finance_files/README.txt")
    if not readme_path.exists():
        with open(readme_path, "w") as f:
            f.write("""Financial Documents Directory (Qdrant Vector Database)
=============================

Place your PDF documents here:
- Investment guides
- Financial planning books
- Market analysis reports
- Retirement planning guides
- Portfolio management strategies
- Risk management documents
- Any other financial education materials

Supported format: PDF only
Maximum file size: 50MB per file

After adding documents, restart the backend server to index them automatically.
Documents are stored in Qdrant cloud for persistent, scalable vector search.

Examples of good documents to add:
1. Beginner's guides to investing
2. Portfolio diversification strategies
3. Risk management frameworks
4. Retirement planning guides
5. Market analysis and trends
6. Tax-efficient investing strategies
7. Emergency fund planning
8. Debt management strategies

Remember: The AI will only answer based on information in these documents!
""")
        print("✓ Created README in finance_files directory")

def check_ollama():
    """Check if Ollama is installed."""
    import subprocess
    try:
        result = subprocess.run(["ollama", "list"], 
                              capture_output=True, 
                              text=True, 
                              timeout=5)
        if result.returncode == 0:
            print("✓ Ollama is installed")
            if "tinyllama" in result.stdout:
                print("✓ tinyllama model is available")
            else:
                print("⚠ tinyllama model not found. Run: ollama pull tinyllama")
        else:
            print("⚠ Ollama is installed but not responding correctly")
    except FileNotFoundError:
        print("✗ Ollama is not installed. Install from: https://ollama.ai")
    except Exception as e:
        print(f"⚠ Could not check Ollama: {e}")

def check_dependencies():
    """Check if required Python packages are installed."""
    required_packages = [
        "fastapi",
        "uvicorn",
        "llama_index",
        "transformers",
        "torch",
        "sentence_transformers"
    ]
    
    missing = []
    for package in required_packages:
        try:
            __import__(package.replace("-", "_"))
            print(f"✓ {package} is installed")
        except ImportError:
            missing.append(package)
            print(f"✗ {package} is NOT installed")
    
    if missing:
        print(f"\n⚠ Missing packages: {', '.join(missing)}")
        print("Install them with: pip install -r requirements.txt")
    else:
        print("\n✓ All required packages are installed")

def main():
    print("="*60)
    print("Financial Advisor - System Setup")
    print("="*60)
    print()
    
    print("Setting up directories...")
    setup_directories()
    print()
    
    print("Checking Ollama installation...")
    check_ollama()
    print()
    
    print("Checking Python dependencies...")
    check_dependencies()
    print()
    
    print("="*60)
    print("Setup Summary")
    print("="*60)
    print("""
Next steps:
1. If Ollama is not installed, install it from: https://ollama.ai
2. Pull the model: ollama pull tinyllama
3. Install missing dependencies: pip install -r requirements.txt
4. Add PDF documents to the 'financial_docs' directory
5. Run the backend: python app.py
6. In another terminal, navigate to frontend and run: npm run dev

Your financial advisor will be ready at: http://localhost:3000
""")

if __name__ == "__main__":
    main()
