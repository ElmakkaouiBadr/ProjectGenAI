"""
Retrieval System for EU Financial Advisor

This module provides high-level retrieval functions that:
1. Query the vector store with optimized search
2. Format results with proper citations
3. Handle filtering and re-ranking (optional)
4. Return structured research findings
"""

import sys
from pathlib import Path
from typing import List, Dict, Optional
import logging

# Add project root to path
project_root = Path(__file__).parent.parent.parent
sys.path.insert(0, str(project_root))

from src.rag.vector_store import ChromaDBManager
from config.config import TOP_K_RESULTS, LOG_LEVEL

# Configure logging
logging.basicConfig(
    level=getattr(logging, LOG_LEVEL),
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


class ResearchRetriever:
    """
    High-level retrieval system for financial research.

    Provides formatted, citation-ready research findings.
    """

    def __init__(self):
        """Initialize the retriever with ChromaDB manager."""
        logger.info("Initializing ResearchRetriever")
        self.db_manager = ChromaDBManager()
        logger.info("ResearchRetriever ready")

    def retrieve_relevant_research(
        self,
        query: str,
        top_k: int = TOP_K_RESULTS,
        filters: Optional[Dict] = None,
        include_scores: bool = True
    ) -> List[Dict]:
        """
        Retrieve relevant research with formatted citations.

        Args:
            query: Search query (e.g., "portfolio allocation moderate risk")
            top_k: Number of results to return
            filters: Optional metadata filters (e.g., {"filename": "vanguard.pdf"})
            include_scores: Whether to include similarity scores

        Returns:
            List of dictionaries containing:
                - content: Document text
                - source: Filename
                - page: Page number
                - citation: Formatted citation string
                - similarity_score: Relevance score (if include_scores=True)
        """
        logger.info(f"Retrieving research for query: '{query}' (top_k={top_k})")

        try:
            # Query vector store
            results = self.db_manager.query(
                query_text=query,
                n_results=top_k,
                where=filters
            )

            # Format results with citations
            formatted_results = []

            for i, (doc_text, metadata, distance) in enumerate(zip(
                results['documents'],
                results['metadatas'],
                results['distances']
            )):
                # Extract metadata
                filename = metadata.get('filename', 'Unknown Source')
                page = metadata.get('page', 'Unknown')

                # Calculate similarity score (1 - distance, where distance is 0-2)
                similarity_score = 1 - (distance / 2)  # Normalize to 0-1 range

                # Create citation
                citation = self._format_citation(filename, page)

                result_dict = {
                    "content": doc_text,
                    "source": filename,
                    "page": page,
                    "citation": citation,
                    "rank": i + 1
                }

                if include_scores:
                    result_dict["similarity_score"] = round(similarity_score, 3)

                formatted_results.append(result_dict)

            logger.info(f"Retrieved {len(formatted_results)} relevant documents")

            return formatted_results

        except Exception as e:
            logger.error(f"Error retrieving research: {e}")
            raise

    def retrieve_as_formatted_text(
        self,
        query: str,
        top_k: int = TOP_K_RESULTS,
        filters: Optional[Dict] = None
    ) -> str:
        """
        Retrieve research and return as formatted text string.

        Useful for passing directly to LLM tools.

        Args:
            query: Search query
            top_k: Number of results to return
            filters: Optional metadata filters

        Returns:
            Formatted string with research findings and citations
        """
        results = self.retrieve_relevant_research(query, top_k, filters)

        if not results:
            return "No relevant research found for this query."

        # Build formatted text
        output_lines = [
            f"Research findings for: '{query}'",
            f"Found {len(results)} relevant sources:",
            ""
        ]

        for result in results:
            output_lines.extend([
                f"--- Source {result['rank']} ---",
                f"Citation: {result['citation']}",
                f"Relevance: {result.get('similarity_score', 'N/A')}",
                "",
                result['content'],
                "",
                ""
            ])

        return "\n".join(output_lines)

    def _format_citation(self, filename: str, page: Optional[int] = None) -> str:
        """
        Format a citation string from metadata.

        Args:
            filename: Name of the PDF file
            page: Page number (if available)

        Returns:
            Formatted citation (e.g., "[Source: vanguard_report.pdf, p. 12]")
        """
        citation = f"[Source: {filename}"

        if page is not None and page != 'Unknown':
            citation += f", p. {page}"

        citation += "]"

        return citation

    def search_by_topic(self, topic: str, top_k: int = TOP_K_RESULTS) -> List[Dict]:
        """
        Search for documents by topic keywords.

        Args:
            topic: Topic to search for (e.g., "diversification", "ETF", "bonds")
            top_k: Number of results to return

        Returns:
            List of relevant documents with citations
        """
        # Enhance query for better retrieval
        enhanced_query = f"financial research on {topic} in EU markets"

        logger.info(f"Searching by topic: '{topic}'")

        return self.retrieve_relevant_research(enhanced_query, top_k)

    def get_collection_statistics(self) -> Dict:
        """
        Get statistics about the research collection.

        Returns:
            Dictionary with collection statistics
        """
        return self.db_manager.get_collection_stats()


def rerank_results(query: str, results: List[Dict]) -> List[Dict]:
    """
    Re-rank results for better relevance (optional enhancement).

    Currently returns results as-is, but could implement:
    - Cross-encoder re-ranking
    - Diversity filtering
    - Recency boosting

    Args:
        query: Original search query
        results: List of result dictionaries

    Returns:
        Re-ranked list of results
    """
    # Placeholder for future re-ranking logic
    logger.info(f"Re-ranking {len(results)} results (currently: pass-through)")

    # Future: Implement cross-encoder or diversity filtering
    # For now, just return results as-is
    return results


def test_retriever():
    """
    Test the retrieval system with sample queries.
    """
    print("\n" + "="*80)
    print("TESTING RESEARCH RETRIEVER")
    print("="*80 + "\n")

    try:
        # Initialize retriever
        print("1. Initializing retriever...")
        retriever = ResearchRetriever()
        print("✓ Retriever initialized\n")

        # Check collection stats
        print("2. Checking collection statistics...")
        stats = retriever.get_collection_statistics()
        print(f"✓ Collection: {stats['name']}")
        print(f"  Documents: {stats['count']}")
        print()

        if stats['count'] == 0:
            print("ℹ Collection is empty. Run this to populate it:")
            print("  python src/rag/preprocess.py\n")
            return

        # Test queries
        test_queries = [
            "portfolio diversification strategy",
            "ETF investment recommendations",
            "risk assessment framework"
        ]

        for query in test_queries:
            print(f"3. Testing query: '{query}'")
            print("-" * 80)

            results = retriever.retrieve_relevant_research(query, top_k=3)

            for result in results:
                print(f"\n  Rank {result['rank']}: {result['citation']}")
                print(f"  Similarity: {result['similarity_score']:.3f}")
                print(f"  Preview: {result['content'][:150]}...")

            print("\n")

        # Test formatted text output
        print("4. Testing formatted text output...")
        print("-" * 80)
        formatted_text = retriever.retrieve_as_formatted_text(
            "portfolio allocation",
            top_k=2
        )
        print(formatted_text[:500] + "...\n")

        print("="*80)
        print("RETRIEVER TEST COMPLETE!")
        print("="*80)

    except Exception as e:
        print(f"\n❌ Error: {e}")
        logger.exception("Test failed")
        raise


if __name__ == "__main__":
    test_retriever()
