"""
Retriever for Healthcare RAG
Handles document retrieval and query processing.
"""

from typing import List, Dict
from langchain_core.documents import Document
from config.settings import TOP_K_RESULTS
from src.utils.logger import logger
from src.rag.document_loader import DocumentLoader


class HealthcareRetriever:
    """Retrieves relevant medical information for queries."""
    
    def __init__(self):
        """Initialize the retriever."""
        self.doc_loader = DocumentLoader()
        self.top_k = TOP_K_RESULTS
        
        # Load vector store
        try:
            self.doc_loader.load_vector_store()
            logger.info("Retriever initialized successfully")
        except Exception as e:
            logger.warning(f"Could not load vector store: {e}")
            logger.info("Will attempt to create new vector store")
            try:
                self.doc_loader.load_and_index_documents()
                self.doc_loader.load_vector_store()
            except Exception as e2:
                logger.error(f"Failed to initialize vector store: {e2}")
    
    def retrieve(self, query: str, k: int = None) -> List[Document]:
        """
        Retrieve relevant documents for a query.
        
        Args:
            query: User's question
            k: Number of documents to retrieve (optional)
            
        Returns:
            List of relevant documents
        """
        if k is None:
            k = self.top_k
        
        logger.info(f"Retrieving documents for query: {query[:50]}...")
        
        try:
            if not self.doc_loader.vector_store:
                logger.error("Vector store not initialized")
                return []
            
            # Retrieve documents
            docs = self.doc_loader.vector_store.similarity_search(query, k=k)
            
            logger.info(f"Retrieved {len(docs)} documents")
            return docs
            
        except Exception as e:
            logger.error(f"Error retrieving documents: {str(e)}")
            return []
    
    def retrieve_with_scores(self, query: str, k: int = None) -> List[tuple]:
        """
        Retrieve documents with similarity scores.
        
        Args:
            query: User's question
            k: Number of documents to retrieve
            
        Returns:
            List of (document, score) tuples
        """
        if k is None:
            k = self.top_k
        
        logger.info(f"Retrieving documents with scores for: {query[:50]}...")
        
        try:
            if not self.doc_loader.vector_store:
                logger.error("Vector store not initialized")
                return []
            
            docs_and_scores = self.doc_loader.vector_store.similarity_search_with_score(query, k=k)
            
            logger.info(f"Retrieved {len(docs_and_scores)} documents with scores")
            return docs_and_scores
            
        except Exception as e:
            logger.error(f"Error retrieving documents: {str(e)}")
            return []
    
    def format_docs(self, docs: List[Document]) -> List[Dict]:
        """
        Format documents for display.
        
        Args:
            docs: List of documents
            
        Returns:
            List of formatted document dictionaries
        """
        formatted = []
        
        for i, doc in enumerate(docs, 1):
            formatted.append({
                "index": i,
                "content": doc.page_content[:500] + "..." if len(doc.page_content) > 500 else doc.page_content,
                "source": doc.metadata.get("source", "Unknown"),
                "full_content": doc.page_content
            })
        
        return formatted