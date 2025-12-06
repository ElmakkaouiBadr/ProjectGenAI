"""
PDF Preprocessing Pipeline for EU Financial Advisor

This module handles:
1. Loading PDF documents from the research directory
2. Chunking documents into manageable pieces
3. Creating embeddings and storing in ChromaDB
"""

import sys
from pathlib import Path
from typing import List, Dict
import logging

# Add project root to path
project_root = Path(__file__).parent.parent.parent
sys.path.insert(0, str(project_root))

from langchain_community.document_loaders import PyPDFLoader, DirectoryLoader
from langchain.text_splitter import RecursiveCharacterTextSplitter
from langchain.schema import Document
from pypdf import PdfReader
from pypdf.errors import DependencyError

from config.config import (
    RESEARCH_DIR,
    PROCESSED_DIR,
    CHUNK_SIZE,
    CHUNK_OVERLAP,
    LOG_LEVEL
)

# Configure logging
logging.basicConfig(
    level=getattr(logging, LOG_LEVEL),
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


def load_single_pdf(pdf_path: Path) -> List[Document]:
    """
    Load a single PDF file, handling encryption with empty password.

    Args:
        pdf_path: Path to the PDF file

    Returns:
        List of Document objects from the PDF

    Raises:
        Exception: If PDF cannot be loaded
    """
    try:
        # Try to read PDF and decrypt if needed
        reader = PdfReader(str(pdf_path))

        # If encrypted, try empty password (common for "secured" reports)
        if reader.is_encrypted:
            logger.info(f"PDF is encrypted, attempting empty password: {pdf_path.name}")
            success = reader.decrypt("")
            if not success:
                raise ValueError("Could not decrypt PDF with empty password")

        # Extract text manually
        documents = []
        for page_num, page in enumerate(reader.pages):
            try:
                text = page.extract_text() or ""
                if text.strip():  # Only add non-empty pages
                    doc = Document(
                        page_content=text,
                        metadata={
                            "source": str(pdf_path),
                            "filename": pdf_path.name,
                            "page": page_num
                        }
                    )
                    documents.append(doc)
            except Exception as page_error:
                logger.warning(f"Could not extract page {page_num} from {pdf_path.name}: {page_error}")

        return documents

    except Exception as e:
        # If manual extraction fails, fall back to PyPDFLoader
        logger.debug(f"Manual extraction failed for {pdf_path.name}, trying PyPDFLoader: {e}")
        loader = PyPDFLoader(str(pdf_path))
        return loader.load()


def load_pdfs(directory_path: Path = RESEARCH_DIR) -> List[Document]:
    """
    Load all PDF files from the research directory.

    Args:
        directory_path: Path to directory containing PDF files

    Returns:
        List of Document objects with content and metadata

    Raises:
        FileNotFoundError: If directory doesn't exist
        ValueError: If no PDFs found in directory
    """
    logger.info(f"Loading PDFs from: {directory_path}")

    if not directory_path.exists():
        raise FileNotFoundError(f"Directory not found: {directory_path}")

    # Check if there are any PDF files
    pdf_files = list(directory_path.glob("*.pdf"))
    if not pdf_files:
        raise ValueError(
            f"No PDF files found in {directory_path}\n"
            f"Please add research papers to this directory."
        )

    logger.info(f"Found {len(pdf_files)} PDF files")

    # Load PDFs individually to handle errors gracefully
    documents = []
    failed_files = []

    for pdf_file in pdf_files:
        try:
            # Use custom loader that handles encryption
            pdf_docs = load_single_pdf(pdf_file)

            documents.extend(pdf_docs)
            logger.info(f"✓ Loaded {len(pdf_docs)} pages from {pdf_file.name}")

        except Exception as e:
            logger.warning(f"✗ Skipping {pdf_file.name}: {str(e)}")
            failed_files.append((pdf_file.name, str(e)))

    if not documents:
        raise ValueError("No documents were successfully loaded. All PDFs failed to load.")

    logger.info(f"Successfully loaded {len(documents)} pages from {len(pdf_files) - len(failed_files)}/{len(pdf_files)} PDFs")

    if failed_files:
        logger.warning(f"Failed to load {len(failed_files)} PDF(s):")
        for filename, error in failed_files:
            logger.warning(f"  - {filename}: {error}")

    return documents


def chunk_documents(
    documents: List[Document],
    chunk_size: int = CHUNK_SIZE,
    chunk_overlap: int = CHUNK_OVERLAP
) -> List[Document]:
    """
    Split documents into smaller chunks for better retrieval.

    Uses RecursiveCharacterTextSplitter which:
    - Tries to keep paragraphs, sentences, and words together
    - Recursively splits by different separators
    - Maintains context with overlap between chunks

    Args:
        documents: List of Document objects to split
        chunk_size: Maximum size of each chunk (default: from config)
        chunk_overlap: Number of characters to overlap between chunks

    Returns:
        List of Document chunks with preserved metadata
    """
    logger.info(f"Chunking {len(documents)} documents (size={chunk_size}, overlap={chunk_overlap})")

    if not documents:
        raise ValueError("No documents provided for chunking")

    # Configure text splitter
    text_splitter = RecursiveCharacterTextSplitter(
        chunk_size=chunk_size,
        chunk_overlap=chunk_overlap,
        length_function=len,
        separators=["\n\n", "\n", ". ", " ", ""]
    )

    # Split documents
    chunks = text_splitter.split_documents(documents)

    # Add chunk index to metadata for tracking
    for i, chunk in enumerate(chunks):
        chunk.metadata['chunk_id'] = i

    logger.info(f"Created {len(chunks)} chunks from {len(documents)} documents")

    return chunks


def save_processed_chunks(chunks: List[Document], output_file: str = "processed_chunks.txt"):
    """
    Save processed chunks to a text file for inspection.

    Args:
        chunks: List of document chunks
        output_file: Name of output file in PROCESSED_DIR
    """
    output_path = PROCESSED_DIR / output_file

    logger.info(f"Saving {len(chunks)} chunks to {output_path}")

    try:
        with open(output_path, 'w', encoding='utf-8') as f:
            for i, chunk in enumerate(chunks):
                f.write(f"\n{'='*80}\n")
                f.write(f"CHUNK {i+1}/{len(chunks)}\n")
                f.write(f"{'='*80}\n")
                f.write(f"Source: {chunk.metadata.get('filename', 'Unknown')}\n")
                f.write(f"Page: {chunk.metadata.get('page', 'Unknown')}\n")
                f.write(f"Chunk ID: {chunk.metadata.get('chunk_id', i)}\n")
                f.write(f"\nContent:\n{chunk.page_content}\n")

        logger.info(f"Successfully saved chunks to {output_path}")

    except Exception as e:
        logger.error(f"Error saving chunks: {e}")
        raise


def create_embeddings_and_store(chunks: List[Document], collection_name: str = "eu_financial_research"):
    """
    Create embeddings for chunks and store in ChromaDB.

    This function will be implemented after vector_store.py is created.

    Args:
        chunks: List of document chunks
        collection_name: Name of ChromaDB collection
    """
    logger.info(f"Creating embeddings and storing {len(chunks)} chunks in collection '{collection_name}'")

    # Import here to avoid circular dependency
    from src.rag.vector_store import ChromaDBManager

    try:
        # Initialize ChromaDB manager
        db_manager = ChromaDBManager(collection_name=collection_name)

        # Add documents to vector store
        db_manager.add_documents(chunks)

        # Get statistics
        stats = db_manager.get_collection_stats()
        logger.info(f"Successfully stored chunks. Collection stats: {stats}")

        return stats

    except Exception as e:
        logger.error(f"Error creating embeddings and storing: {e}")
        raise


def main():
    """
    Main preprocessing pipeline:
    1. Load PDFs from research directory
    2. Chunk documents
    3. Save processed chunks (optional)
    4. Create embeddings and store in ChromaDB
    """
    print("\n" + "="*80)
    print("EU FINANCIAL ADVISOR - RAG PREPROCESSING PIPELINE")
    print("="*80 + "\n")

    try:
        # Step 1: Load PDFs
        print("Step 1: Loading PDFs...")
        documents = load_pdfs()
        print(f"✓ Loaded {len(documents)} pages from PDF files\n")

        # Step 2: Chunk documents
        print("Step 2: Chunking documents...")
        chunks = chunk_documents(documents)
        print(f"✓ Created {len(chunks)} chunks\n")

        # Step 3: Save processed chunks (for inspection)
        print("Step 3: Saving processed chunks...")
        save_processed_chunks(chunks)
        print(f"✓ Saved chunks to {PROCESSED_DIR / 'processed_chunks.txt'}\n")

        # Step 4: Create embeddings and store
        print("Step 4: Creating embeddings and storing in ChromaDB...")
        stats = create_embeddings_and_store(chunks)
        print(f"✓ Successfully created vector database")
        print(f"  Total documents: {stats.get('count', 'Unknown')}\n")

        print("="*80)
        print("PREPROCESSING COMPLETE!")
        print("="*80)
        print("\nNext steps:")
        print("1. Test retrieval with: python src/rag/retriever.py")
        print("2. Build tools in: src/tools/")
        print("3. Build agent in: src/agents/financial_advisor.py")

    except FileNotFoundError as e:
        print(f"\n❌ Error: {e}")
        print(f"\nPlease add PDF research papers to: {RESEARCH_DIR}")
        print("Suggested sources:")
        print("  - SSRN.com (free academic papers)")
        print("  - Google Scholar")
        print("  - Vanguard Research (vanguard.com/research)")
        print("  - ECB Reports (ecb.europa.eu)")

    except ValueError as e:
        print(f"\n❌ Error: {e}")

    except Exception as e:
        logger.exception("Unexpected error during preprocessing")
        print(f"\n❌ Unexpected error: {e}")
        raise


if __name__ == "__main__":
    main()
