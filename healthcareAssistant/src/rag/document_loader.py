"""
Document Loader for Healthcare RAG
Loads and processes medical documents, creates embeddings, and manages vector store.
"""

import os
from pathlib import Path
from typing import List
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_community.document_loaders import TextLoader, DirectoryLoader
from langchain_openai import OpenAIEmbeddings
from langchain_community.vectorstores import FAISS
from config.settings import (
    KNOWLEDGE_BASE_DIR,
    VECTOR_STORE_DIR,
    CHUNK_SIZE,
    CHUNK_OVERLAP,
    OPENAI_API_KEY,
    EMBEDDING_MODEL
)
from src.utils.logger import logger


class DocumentLoader:
    """Handles loading and indexing of medical documents."""
    
    def __init__(self):
        """Initialize the document loader."""
        self.knowledge_base_dir = KNOWLEDGE_BASE_DIR
        self.vector_store_dir = VECTOR_STORE_DIR
        self.embeddings = OpenAIEmbeddings(
            model=EMBEDDING_MODEL,
            openai_api_key=OPENAI_API_KEY
        )
        self.text_splitter = RecursiveCharacterTextSplitter(
            chunk_size=CHUNK_SIZE,
            chunk_overlap=CHUNK_OVERLAP,
            length_function=len,
            separators=["\n\n", "\n", ". ", " ", ""]
        )
        self.vector_store = None
        
    def load_documents(self) -> List:
        """
        Load documents from the knowledge base directory.
        
        Returns:
            List of loaded documents
        """
        logger.info(f"Loading documents from {self.knowledge_base_dir}")
        
        try:
            # Load text files
            loader = DirectoryLoader(
                str(self.knowledge_base_dir),
                glob="**/*.txt",
                loader_cls=TextLoader,
                loader_kwargs={'encoding': 'utf-8'}
            )
            documents = loader.load()
            
            logger.info(f"Loaded {len(documents)} documents")
            return documents
            
        except Exception as e:
            logger.error(f"Error loading documents: {str(e)}")
            return []
    
    def split_documents(self, documents: List) -> List:
        """
        Split documents into chunks.
        
        Args:
            documents: List of documents
            
        Returns:
            List of document chunks
        """
        logger.info("Splitting documents into chunks")
        
        try:
            chunks = self.text_splitter.split_documents(documents)
            logger.info(f"Created {len(chunks)} chunks")
            return chunks
            
        except Exception as e:
            logger.error(f"Error splitting documents: {str(e)}")
            return []
    
    def create_vector_store(self, chunks: List):
        """
        Create and save vector store from document chunks.
        
        Args:
            chunks: List of document chunks
        """
        logger.info("Creating vector store")
        
        try:
            # Create vector store
            self.vector_store = FAISS.from_documents(chunks, self.embeddings)
            
            # Save vector store
            self.vector_store.save_local(str(self.vector_store_dir))
            logger.info(f"Vector store saved to {self.vector_store_dir}")
            
        except Exception as e:
            logger.error(f"Error creating vector store: {str(e)}")
            raise
    
    def load_vector_store(self):
        """Load existing vector store."""
        logger.info("Loading vector store")
        
        try:
            self.vector_store = FAISS.load_local(
                str(self.vector_store_dir),
                self.embeddings,
                allow_dangerous_deserialization=True
            )
            logger.info("Vector store loaded successfully")
            
        except Exception as e:
            logger.error(f"Error loading vector store: {str(e)}")
            raise
    
    def load_and_index_documents(self):
        """Complete pipeline: load, split, and index documents."""
        logger.info("Starting document indexing pipeline")
        
        try:
            # Load documents
            documents = self.load_documents()
            
            if not documents:
                logger.warning("No documents found to index")
                return
            
            # Split into chunks
            chunks = self.split_documents(documents)
            
            if not chunks:
                logger.warning("No chunks created")
                return
            
            # Create vector store
            self.create_vector_store(chunks)
            
            logger.info("Document indexing completed successfully")
            
        except Exception as e:
            logger.error(f"Error in indexing pipeline: {str(e)}")
            raise