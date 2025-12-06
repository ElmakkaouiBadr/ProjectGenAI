"""
Reset ChromaDB Vector Store

Use this script to clear the vector database before re-running preprocessing.
This prevents duplicate documents when processing the same PDFs again.
"""

import sys
from pathlib import Path

# Add project root to path
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))

from src.rag.vector_store import ChromaDBManager
from config.config import CHROMA_COLLECTION_NAME

def main():
    print("\n" + "="*80)
    print("RESET CHROMADB VECTOR STORE")
    print("="*80 + "\n")

    print("⚠️  WARNING: This will delete ALL documents from the vector store!")
    response = input("Are you sure you want to continue? (yes/no): ").strip().lower()

    if response != "yes":
        print("\n❌ Reset cancelled.")
        return

    try:
        # Initialize manager
        print("\nInitializing ChromaDB manager...")
        manager = ChromaDBManager(collection_name=CHROMA_COLLECTION_NAME)

        # Get current stats
        stats_before = manager.get_collection_stats()
        print(f"Current collection has {stats_before['count']} documents")

        # Reset collection
        print("\nResetting collection...")
        manager.reset_collection()

        # Verify
        stats_after = manager.get_collection_stats()
        print(f"✓ Collection reset complete. Now has {stats_after['count']} documents\n")

        print("="*80)
        print("You can now run: python src/rag/preprocess.py")
        print("="*80 + "\n")

    except Exception as e:
        print(f"\n❌ Error: {e}")
        return 1

    return 0

if __name__ == "__main__":
    sys.exit(main())
