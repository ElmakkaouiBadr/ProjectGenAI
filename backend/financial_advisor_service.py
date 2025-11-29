import logging
from typing import Dict, List, Tuple, Optional, Any
from pathlib import Path
from llama_index.core import (
    VectorStoreIndex,
    SimpleDirectoryReader,
    Settings,
    StorageContext
)
from llama_index.llms.ollama import Ollama
from llama_index.embeddings.huggingface import HuggingFaceEmbedding
from llama_index.vector_stores.qdrant import QdrantVectorStore
from qdrant_client import QdrantClient
from qdrant_client.models import Distance, VectorParams

logger = logging.getLogger(__name__)

class FinancialAdvisorService:
    def __init__(self, docs_dir: str = "finance_files"):
        """Initialize the financial advisor service with PDF document processing using Qdrant."""
        self.docs_dir = Path(docs_dir)
        self.docs_dir.mkdir(exist_ok=True)
        
        # Qdrant configuration
        self.qdrant_url = "https://3000c1d2-8057-4c73-b4c2-c754c1531fc0.europe-west3-0.gcp.cloud.qdrant.io"
        self.qdrant_api_key = "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJhY2Nlc3MiOiJtIn0.OtzF4Pb-suFUN7KKoofmHvahIlmcOKqkugfG6SJHhSM"
        self.collection_name = "financial_documents"
        
        # Configure LLM and embedding model
        Settings.llm = Ollama(
            model="tinydolphin:1.1b",  # Faster alternative to tinyllama
            temperature=0.1,  # Very low temperature for faster, more focused responses
            request_timeout=300.0,  # 5 minute timeout for slower hardware
            num_predict=512,  # Limit response length for speed
            num_ctx=2048  # Smaller context window for speed
        )
        
        Settings.embed_model = HuggingFaceEmbedding(
            model_name="sentence-transformers/all-MiniLM-L6-v2"
        )
        
        # Initialize Qdrant client
        self.qdrant_client = QdrantClient(
            url=self.qdrant_url,
            api_key=self.qdrant_api_key,
            timeout=60.0
        )
        
        # Session tracking
        self.conversation_history: Dict[str, List[Dict[str, str]]] = {}
        
        # Multi-turn question collection tracking
        self.collecting_questions: Dict[str, List[str]] = {}  # session_id -> [questions]
        self.waiting_for_confirmation: Dict[str, bool] = {}  # session_id -> bool
        
        # Initialize Qdrant collection and load/create index
        self._initialize_qdrant_collection()
        self.index = self._load_or_create_index()
        
        logger.info("Financial Advisor Service initialized successfully with Qdrant")
    
    def _initialize_qdrant_collection(self):
        """Initialize or ensure Qdrant collection exists."""
        try:
            # Check if collection exists
            collections = self.qdrant_client.get_collections().collections
            collection_exists = any(col.name == self.collection_name for col in collections)
            
            if not collection_exists:
                # Create collection with appropriate vector size (384 for all-MiniLM-L6-v2)
                self.qdrant_client.create_collection(
                    collection_name=self.collection_name,
                    vectors_config=VectorParams(size=384, distance=Distance.COSINE)
                )
                logger.info(f"Created Qdrant collection: {self.collection_name}")
            else:
                logger.info(f"Using existing Qdrant collection: {self.collection_name}")
        except Exception as e:
            logger.error(f"Error initializing Qdrant collection: {e}", exc_info=True)
            raise
    
    def _load_or_create_index(self) -> Optional[VectorStoreIndex]:
        """Load existing index from Qdrant or create new one from PDF documents."""
        try:
            # Check if collection has documents
            collection_info = self.qdrant_client.get_collection(self.collection_name)
            
            if collection_info.points_count > 0:
                logger.info(f"Found {collection_info.points_count} documents in Qdrant")
                # Create vector store and index from existing Qdrant collection
                vector_store = QdrantVectorStore(
                    client=self.qdrant_client,
                    collection_name=self.collection_name
                )
                storage_context = StorageContext.from_defaults(vector_store=vector_store)
                index = VectorStoreIndex.from_vector_store(
                    vector_store=vector_store,
                    storage_context=storage_context
                )
                logger.info("Index loaded successfully from Qdrant")
                return index
            else:
                logger.info("Qdrant collection is empty, creating new index from documents")
                return self._create_index_from_documents()
        except Exception as e:
            logger.warning(f"Could not load existing index from Qdrant: {e}")
            return self._create_index_from_documents()
    
    def _create_index_from_documents(self) -> Optional[VectorStoreIndex]:
        """Create a new index from PDF documents and store in Qdrant."""
        try:
            # Check if any PDF files exist
            pdf_files = list(self.docs_dir.glob("*.pdf"))
            
            if not pdf_files:
                logger.warning("No PDF documents found. Please upload financial documents to finance_files/ directory.")
                return None
            
            logger.info(f"Loading {len(pdf_files)} PDF documents from {self.docs_dir}...")
            
            # Load documents
            documents = SimpleDirectoryReader(
                input_dir=str(self.docs_dir),
                required_exts=[".pdf"],
                recursive=False
            ).load_data()
            
            logger.info(f"Loaded {len(documents)} document chunks")
            
            # Create Qdrant vector store
            vector_store = QdrantVectorStore(
                client=self.qdrant_client,
                collection_name=self.collection_name
            )
            
            storage_context = StorageContext.from_defaults(vector_store=vector_store)
            
            # Create index and store in Qdrant
            index = VectorStoreIndex.from_documents(
                documents, 
                storage_context=storage_context,
                show_progress=True
            )
            
            logger.info("Document index created and stored in Qdrant successfully")
            return index
            
        except Exception as e:
            logger.error(f"Error creating index: {e}", exc_info=True)
            return None
    
    def reload_documents(self):
        """Reload the document index when new PDFs are uploaded."""
        logger.info("Reloading document index...")
        self.index = self._create_index_from_documents()
    
    def _is_casual_greeting(self, query: str) -> bool:
        """Check if query is just a casual greeting that doesn't need document search."""
        casual_phrases = [
            "hello", "hi", "hey", "greetings", "good morning", "good afternoon", 
            "good evening", "howdy", "what's up", "whats up", "sup", "yo",
            "how are you", "how r u"
        ]
        query_lower = query.lower().strip()
        # Check if query is just a greeting (5 words or less and matches patterns)
        if len(query_lower.split()) <= 5:
            for phrase in casual_phrases:
                if phrase in query_lower:
                    return True
        return False
    
    def _is_confirmation(self, query: str) -> bool:
        """Check if user is confirming they're done asking questions."""
        confirmations = [
            "yes", "yeah", "yep", "yup", "sure", "ok", "okay", "that's all",
            "thats all", "that's everything", "thats everything", "all set",
            "done", "nothing else", "no more", "i'm done", "im done", "go ahead",
            "please search", "search now", "that is all", "that is everything",
            "everything", "all", "confirmed", "proceed", "ready"
        ]
        query_lower = query.lower().strip()
        
        # Direct match for short confirmations
        if query_lower in confirmations:
            return True
        
        # Check if confirmation phrase is in the query
        for conf in confirmations:
            if conf in query_lower:
                # Make sure it's not a negation
                if "not " + conf not in query_lower and "n't " + conf not in query_lower:
                    return True
        
        return False
    
    def _is_continuation(self, query: str) -> bool:
        """Check if user wants to ask more questions."""
        continuations = [
            "no", "nope", "not yet", "one more", "another", "also", "and",
            "wait", "hold on", "i have another", "more questions"
        ]
        query_lower = query.lower().strip()
        return any(cont in query_lower for cont in continuations)
    
    def process_query(self, user_query: str, session_id: str) -> Tuple[str, List[str]]:
        """Process a financial query and return response with sources."""
        try:
            # Initialize session tracking if needed
            if session_id not in self.conversation_history:
                self.conversation_history[session_id] = []
            if session_id not in self.collecting_questions:
                self.collecting_questions[session_id] = []
            if session_id not in self.waiting_for_confirmation:
                self.waiting_for_confirmation[session_id] = False
            
            # Handle casual greetings
            if self._is_casual_greeting(user_query):
                greeting_response = (
                    "Hello! I'm your Financial Advisor assistant. 💼\n\n"
                    "Please tell me all your financial questions, and I'll research comprehensive answers for you. "
                    "You can ask multiple questions, and when you're done, just let me know!\n\n"
                    "What would you like to know about finance?"
                )
                logger.info("Responded to casual greeting")
                return (greeting_response, [])
            
            # Check if index exists
            if self.index is None:
                return (
                    "I don't have any financial documents to reference yet. "
                    "Please upload PDF documents containing financial information.",
                    []
                )
            
            # If waiting for confirmation
            if self.waiting_for_confirmation[session_id]:
                if self._is_confirmation(user_query):
                    # User confirmed - process all collected questions
                    logger.info(f"User confirmed. Processing {len(self.collecting_questions[session_id])} questions")
                    response_text, sources = self._process_collected_questions(session_id)
                    
                    # Reset collection state
                    self.collecting_questions[session_id] = []
                    self.waiting_for_confirmation[session_id] = False
                    
                    return (response_text, sources)
                else:
                    # User wants to add more questions
                    logger.info("User wants to add more questions")
                    self.waiting_for_confirmation[session_id] = False
                    self.collecting_questions[session_id].append(user_query)
                    
                    questions_list = "\n".join([f"{i+1}. {q}" for i, q in enumerate(self.collecting_questions[session_id])])
                    return (
                        f"Got it! I've added your question.\n\n**Your questions so far:**\n{questions_list}\n\n"
                        f"Any more questions, or is that everything?",
                        []
                    )
            
            # Collecting questions mode
            else:
                # Add question to collection
                self.collecting_questions[session_id].append(user_query)
                logger.info(f"Collected question {len(self.collecting_questions[session_id])} from session {session_id[:8]}")
                
                # Ask if they have more questions
                self.waiting_for_confirmation[session_id] = True
                
                questions_list = "\n".join([f"{i+1}. {q}" for i, q in enumerate(self.collecting_questions[session_id])])
                
                return (
                    f"Thank you! I've noted your question.\n\n**Your questions so far:**\n{questions_list}\n\n"
                    f"Do you have any more questions, or is that everything? (I'll research all your questions together)",
                    []
                )
        
        except Exception as e:
            logger.error(f"Error in process_query: {e}", exc_info=True)
            return (
                "I apologize, but I encountered an error. Please try again.",
                []
            )
    
    def _process_collected_questions(self, session_id: str) -> Tuple[str, List[str]]:
        """Process all collected questions in one comprehensive search."""
        try:
            questions = self.collecting_questions[session_id]
            if not questions:
                return ("No questions to process.", [])
            
            # Combine all questions into one comprehensive query
            combined_query = "Please provide comprehensive answers to these financial questions:\n\n"
            for i, question in enumerate(questions, 1):
                combined_query += f"{i}. {question}\n"
            
            logger.info(f"Processing {len(questions)} combined questions with single search")
            
            # Add to conversation history
            self.conversation_history[session_id].append({
                "role": "user",
                "content": combined_query
            })
            
            # Build context from conversation history
            context = self._build_context(session_id)
            
            # Create query engine (optimized for slower hardware)
            query_engine = self.index.as_query_engine(
                similarity_top_k=3,  # Get more chunks for multiple questions
                response_mode="simple_summarize"
            )
            
            # Enhanced prompt for financial advice
            enhanced_query = self._create_financial_prompt(combined_query, context)
            
            # Query the index
            response = query_engine.query(enhanced_query)
            
            # Extract sources
            sources = []
            if hasattr(response, 'source_nodes'):
                for node in response.source_nodes:
                    if hasattr(node, 'node') and hasattr(node.node, 'metadata'):
                        file_name = node.node.metadata.get('file_name', 'Unknown')
                        if file_name not in sources:
                            sources.append(file_name)
            
            response_text = str(response)
            
            # Add response to history
            self.conversation_history[session_id].append({
                "role": "assistant",
                "content": response_text
            })
            
            # Keep only last 10 exchanges to manage memory
            if len(self.conversation_history[session_id]) > 20:
                self.conversation_history[session_id] = self.conversation_history[session_id][-20:]
            
            logger.info(f"Query processed successfully. Sources: {sources}")
            return response_text, sources
            
        except Exception as e:
            logger.error(f"Error processing query: {e}", exc_info=True)
            return (
                "I apologize, but I encountered an error while processing your question. "
                "Please try rephrasing your question or ask something else.",
                []
            )
    
    def _build_context(self, session_id: str) -> str:
        """Build context from recent conversation history."""
        history = self.conversation_history.get(session_id, [])
        if not history:
            return ""
        
        # Get last 3 exchanges
        recent = history[-6:] if len(history) > 6 else history
        context_parts = []
        
        for msg in recent:
            role = "User" if msg["role"] == "user" else "Assistant"
            context_parts.append(f"{role}: {msg['content']}")
        
        return "\n".join(context_parts)
    
    def _create_financial_prompt(self, query: str, context: str) -> str:
        """Create an enhanced prompt for financial advice."""
        base_prompt = f"""You are a professional financial advisor. Your role is to provide clear, accurate financial guidance based ONLY on the information contained in the uploaded financial documents.

IMPORTANT GUIDELINES:
1. Base your answers EXCLUSIVELY on the information from the provided documents
2. If the documents don't contain relevant information, clearly state that
3. Provide specific, actionable advice when possible
4. Cite concepts or strategies from the documents
5. Be cautious and encourage consulting with a certified financial advisor for personalized advice
6. Consider the user's situation based on the conversation context

"""
        
        if context:
            base_prompt += f"\nCONVERSATION HISTORY:\n{context}\n"
        
        base_prompt += f"\nUSER QUESTION: {query}\n\nProvide a helpful, accurate response based on the financial documents:"
        
        return base_prompt

# Initialize global service
try:
    query_engine = FinancialAdvisorService(docs_dir="finance_files")
    logger.info("Financial Advisor Service initialized successfully")
except Exception as e:
    logger.error(f"Failed to initialize Financial Advisor Service: {e}")
    query_engine = None
