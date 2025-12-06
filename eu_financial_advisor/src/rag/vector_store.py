"""
ChromaDB Vector Store Management for EU Financial Advisor

This module provides a wrapper around ChromaDB for:
1. Initializing and managing vector store collections
2. Adding documents with embeddings
3. Querying for relevant documents
4. Managing collection statistics
"""

import sys
from pathlib import Path
from typing import List, Dict, Optional
import logging

# Add project root to path
project_root = Path(__file__).parent.parent.parent
sys.path.insert(0, str(project_root))

import chromadb
from chromadb.config import Settings
from langchain.schema import Document
from sentence_transformers import SentenceTransformer

from config.config import (
    CHROMA_DB_DIR,
    CHROMA_COLLECTION_NAME,
    EMBEDDING_PROVIDER,
    EMBEDDING_MODEL,
    LOG_LEVEL
)

# Configure logging
logging.basicConfig(
    level=getattr(logging, LOG_LEVEL),
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


class ChromaDBManager:
    """
    Manager class for ChromaDB vector store operations.

    Handles document storage, retrieval, and embedding generation
    using local sentence-transformers models.
    """

    def __init__(
        self,
        persist_directory: Path = CHROMA_DB_DIR,
        collection_name: str = CHROMA_COLLECTION_NAME
    ):
        """
        Initialize ChromaDB client and collection.

        Args:
            persist_directory: Directory to store ChromaDB data
            collection_name: Name of the collection to use
        """
        self.persist_directory = persist_directory
        self.collection_name = collection_name

        logger.info(f"Initializing ChromaDB at {persist_directory}")

        # Initialize ChromaDB client with persistence
        try:
            self.client = chromadb.PersistentClient(
                path=str(persist_directory),
                settings=Settings(
                    anonymized_telemetry=False,
                    allow_reset=True
                )
            )
            logger.info("ChromaDB client initialized successfully")

        except Exception as e:
            logger.error(f"Failed to initialize ChromaDB client: {e}")
            raise

        # Initialize embedding function
        self._initialize_embedding_function()

        # Get or create collection
        try:
            self.collection = self.client.get_or_create_collection(
                name=collection_name,
                metadata={"description": "EU Financial Research Papers"}
            )
            logger.info(f"Collection '{collection_name}' ready (count: {self.collection.count()})")

        except Exception as e:
            logger.error(f"Failed to get/create collection: {e}")
            raise

    def _initialize_embedding_function(self):
        """Initialize the embedding model based on provider configuration."""
        if EMBEDDING_PROVIDER == "sentence-transformers":
            logger.info(f"Loading sentence-transformers model: {EMBEDDING_MODEL}")
            try:
                self.embedding_model = SentenceTransformer(EMBEDDING_MODEL)
                logger.info("Embedding model loaded successfully")
            except Exception as e:
                logger.error(f"Failed to load embedding model: {e}")
                raise

        elif EMBEDDING_PROVIDER == "openai":
            # Placeholder for OpenAI embeddings (future feature)
            raise NotImplementedError("OpenAI embeddings not yet implemented")

        else:
            raise ValueError(f"Unsupported embedding provider: {EMBEDDING_PROVIDER}")

    def _generate_embeddings(self, texts: List[str]) -> List[List[float]]:
        """
        Generate embeddings for a list of texts.

        Args:
            texts: List of text strings to embed

        Returns:
            List of embedding vectors
        """
        try:
            embeddings = self.embedding_model.encode(
                texts,
                show_progress_bar=True,
                convert_to_numpy=True
            )
            return embeddings.tolist()

        except Exception as e:
            logger.error(f"Error generating embeddings: {e}")
            raise

    def add_documents(self, documents: List[Document]) -> Dict[str, int]:
        """
        Add documents to the vector store with embeddings.

        Args:
            documents: List of LangChain Document objects

        Returns:
            Dictionary with statistics about added documents
        """
        if not documents:
            logger.warning("No documents provided to add")
            return {"added": 0, "total": self.collection.count()}

        logger.info(f"Adding {len(documents)} documents to collection '{self.collection_name}'")

        try:
            # Prepare data for ChromaDB
            texts = [doc.page_content for doc in documents]
            metadatas = [doc.metadata for doc in documents]
            ids = [f"doc_{i}_{doc.metadata.get('chunk_id', i)}" for i, doc in enumerate(documents)]

            # Generate embeddings
            logger.info("Generating embeddings...")
            embeddings = self._generate_embeddings(texts)

            # Add to ChromaDB in batches (to avoid memory issues)
            batch_size = 100
            total_batches = (len(documents) + batch_size - 1) // batch_size

            for i in range(0, len(documents), batch_size):
                batch_num = (i // batch_size) + 1
                logger.info(f"Adding batch {batch_num}/{total_batches}")

                end_idx = min(i + batch_size, len(documents))

                self.collection.add(
                    embeddings=embeddings[i:end_idx],
                    documents=texts[i:end_idx],
                    metadatas=metadatas[i:end_idx],
                    ids=ids[i:end_idx]
                )

            final_count = self.collection.count()
            logger.info(f"Successfully added {len(documents)} documents. Total in collection: {final_count}")

            return {
                "added": len(documents),
                "total": final_count
            }

        except Exception as e:
            logger.error(f"Error adding documents: {e}")
            raise

    def query(
        self,
        query_text: str,
        n_results: int = 5,
        where: Optional[Dict] = None,
        where_document: Optional[Dict] = None
    ) -> Dict:
        """
        Query the vector store for relevant documents.

        Args:
            query_text: The search query
            n_results: Number of results to return (default: 5)
            where: Optional metadata filter (e.g., {"filename": "report.pdf"})
            where_document: Optional document content filter

        Returns:
            Dictionary containing:
                - ids: List of document IDs
                - documents: List of document texts
                - metadatas: List of metadata dicts
                - distances: List of distance scores (lower = more similar)
        """
        logger.info(f"Querying collection for: '{query_text[:50]}...' (n={n_results})")

        try:
            # Generate query embedding
            query_embedding = self._generate_embeddings([query_text])[0]

            # Query ChromaDB
            results = self.collection.query(
                query_embeddings=[query_embedding],
                n_results=n_results,
                where=where,
                where_document=where_document,
                include=["documents", "metadatas", "distances"]
            )

            logger.info(f"Found {len(results['ids'][0])} results")

            return {
                "ids": results["ids"][0],
                "documents": results["documents"][0],
                "metadatas": results["metadatas"][0],
                "distances": results["distances"][0]
            }

        except Exception as e:
            logger.error(f"Error querying collection: {e}")
            raise

    def get_collection_stats(self) -> Dict:
        """
        Get statistics about the collection.

        Returns:
            Dictionary with collection information
        """
        try:
            count = self.collection.count()
            metadata = self.collection.metadata

            return {
                "name": self.collection_name,
                "count": count,
                "metadata": metadata,
                "persist_directory": str(self.persist_directory)
            }

        except Exception as e:
            logger.error(f"Error getting collection stats: {e}")
            raise

    def delete_collection(self):
        """
        Delete the entire collection (use with caution!).
        """
        logger.warning(f"Deleting collection '{self.collection_name}'")

        try:
            self.client.delete_collection(name=self.collection_name)
            logger.info(f"Collection '{self.collection_name}' deleted")

        except Exception as e:
            logger.error(f"Error deleting collection: {e}")
            raise

    def reset_collection(self):
        """
        Reset the collection by deleting and recreating it.
        """
        logger.warning(f"Resetting collection '{self.collection_name}'")

        try:
            self.delete_collection()
            self.collection = self.client.get_or_create_collection(
                name=self.collection_name,
                metadata={"description": "EU Financial Research Papers"}
            )
            logger.info(f"Collection '{self.collection_name}' reset successfully")

        except Exception as e:
            logger.error(f"Error resetting collection: {e}")
            raise


def test_vector_store():
    """
    Test function to verify ChromaDB setup.
    """
    print("\n" + "="*80)
    print("TESTING CHROMADB VECTOR STORE")
    print("="*80 + "\n")

    try:
        # Initialize manager
        print("1. Initializing ChromaDB manager...")
        manager = ChromaDBManager()
        print("✓ ChromaDB initialized\n")

        # Check collection stats
        print("2. Checking collection statistics...")
        stats = manager.get_collection_stats()
        print(f"✓ Collection: {stats['name']}")
        print(f"  Documents: {stats['count']}")
        print(f"  Location: {stats['persist_directory']}\n")

        if stats['count'] == 0:
            print("ℹ Collection is empty. Run preprocess.py to add documents.\n")
        else:
            # Test query
            print("3. Testing query...")
            test_query = "portfolio diversification strategy"
            results = manager.query(test_query, n_results=3)

            print(f"✓ Query: '{test_query}'")
            print(f"  Found {len(results['documents'])} results\n")

            for i, (doc, metadata, distance) in enumerate(zip(
                results['documents'],
                results['metadatas'],
                results['distances']
            ), 1):
                print(f"  Result {i}:")
                print(f"    Source: {metadata.get('filename', 'Unknown')}")
                print(f"    Page: {metadata.get('page', 'Unknown')}")
                print(f"    Similarity: {1 - distance:.3f}")
                print(f"    Preview: {doc[:100]}...")
                print()

        print("="*80)
        print("VECTOR STORE TEST COMPLETE!")
        print("="*80)

    except Exception as e:
        print(f"\n❌ Error: {e}")
        logger.exception("Test failed")
        raise


if __name__ == "__main__":
    test_vector_store()
