from __future__ import annotations

import os
from pathlib import Path
from typing import Any, Dict, List, Optional, Union

from llama_index.core import Document
from llama_index.core.schema import TextNode
from llama_index.readers.file import FileReader, MarkdownReader
from pydantic import BaseModel, Field, validator


class ParsedDocumentData(BaseModel):
    """
    Pydantic model representing the structured extraction of a file.
    Ensures consistent metadata and text extraction across the RAG pipeline.
    """
    text: str
    metadata: Dict[str, Any]
    file_path: str
    file_size: int
    content_type: str

    class Config:
        arbitrary_types_allowed = True

    @validator('metadata', pre=True)
    def validate_metadata(cls, v: Any) -> Dict[str, Any]:
        if not isinstance(v, dict):
            return {}
        return v


class FileParser:
    """
    FileParser handles the extraction of text and metadata from various code
    and documentation formats for the Dev Local Knowledge Engine.
    
    Supports .md, .py, .js, and .txt formats using llama-index readers.
    Implements robust error handling and type-safe output via Pydantic.
    """

    def __init__(self) -> None:
        """
        Initialize the FileParser with supported readers.
        """
        self._file_reader = FileReader()
        self._markdown_reader = MarkdownReader()
        self._supported_extensions: List[str] = [".md", ".py", ".js", ".txt"]

    def parse_file(self, file_path: Union[str, Path]) -> ParsedDocumentData:
        """
        Parse a single file and extract text and metadata.

        Args:
            file_path: The path to the file to parse. Can be a string or Path object.

        Returns:
            ParsedDocumentData: A validated Pydantic model containing the extracted text and metadata.

        Raises:
            FileNotFoundError: If the specified file path does not exist.
            PermissionError: If the file cannot be read due to permissions.
            NotImplementedError: If the file extension is not supported.
            RuntimeError: If general file reading or parsing fails.
        """
        path_obj = Path(file_path)

        try:
            if not path_obj.exists():
                raise FileNotFoundError(f"File not found: {path_obj}")
            
            if not path_obj.is_file():
                raise FileNotFoundError(f"Path is not a file: {path_obj}")

            extension = path_obj.suffix.lower()

            if extension not in self._supported_extensions:
                raise NotImplementedError(f"Unsupported file extension: {extension}")

            content, metadata = self._read_file_content(path_obj)

            text = str(content)
            
            # Extract standard metadata
            meta = {
                "file_name": path_obj.name,
                "file_extension": extension,
                "file_path": str(path_obj.absolute()),
                "file_size": path_obj.stat().st_size,
                "parsed_by": "FileParser"
            }
            meta.update(metadata)

            return ParsedDocumentData(
                text=text,
                metadata=meta,
                file_path=str(path_obj.absolute()),
                file_size=path_obj.stat().st_size,