import os
import logging
from pathlib import Path
from typing import List, Optional, Dict, Any
from datetime import datetime

from llama_index.core import Document, TextNode
from llama_index.core.node_parser import SimpleNodeParser
from llama_index.vector_stores.chroma import ChromaVectorStore
import chromadb
from chromadb.config import Settings
from sqlalchemy import create_engine, Column, Integer, String, DateTime, Text, Boolean
from sqlalchemy.orm import sessionmaker, declarative_base, Session
from pydantic import BaseModel, Field, validator

# Configure logger
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Define Pydantic models for data validation
class IndexedFileInfo(BaseModel):
    file_path: str
    file_name: str
    file_size: int
    last_modified: str
    is_indexed: bool
    document_count: int
    created_at: datetime

    class Config:
        arbitrary_types_allowed = True

class IndexMetadata(BaseModel):
    repository_path: str
    total_files: int
    total_documents: int
    status: str
    error_message: Optional[str] = None
    completed_at: Optional[datetime] = None

# Define SQLAlchemy models for persistence
Base = declarative_base()

class IndexedFileDB(Base):
    __tablename__ = 'indexed_files'
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    file_path = Column(String(255), nullable=False)
    file_name = Column(String(100), nullable=False)
    file_size = Column(Integer, nullable=False)
    last_modified = Column(DateTime, nullable=False)
    is_indexed = Column(Boolean, default=False)
    created_at = Column(DateTime, default=datetime.utcnow)

class IndexRunDB(Base):
    __tablename__ = 'index_runs'
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    repository_path = Column(String(255), nullable=False)
    total_files = Column(Integer, nullable=False)
    total_documents = Column(Integer, nullable=False)
    status = Column(String(50), nullable=False)
    error_message = Column(Text)
    completed_at = Column(DateTime)

class RepoIndexer:
    """
    A class responsible for scanning local repositories, extracting code and documentation,
    and indexing them into a vector store for RAG operations.
    """
    
    EXCLUDED_DIRS = {'.git', '.venv', '__pycache__', 'node_modules', '.gitignore'}
    SUPPORTED_EXTENSIONS = {'.py', '.md', '.txt', '.java', '.js', '.ts', '.cpp', '.h', '.go', '.rs', '.sql', '.yaml', '.yml', '.json', '.toml'}

    def __init__(self, db_path: str = "indexing_engine.db", vector_store_path: str = "chroma_store"):
        """
        Initializes the RepoIndexer with database and vector store paths.
        
        Args:
            db_path: Path to the SQLite database file.
            vector_store_path: Path to the ChromaDB persistent directory.
        """
        self.db_path = db_path
        self.vector_store_path = vector_store