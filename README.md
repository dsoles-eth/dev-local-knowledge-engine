# Dev Local Knowledge Engine

[![Python Version](https://img.shields.io/badge/Python-3.9+-blue.svg)](https://www.python.org/)
[![License](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)
[![GitHub Stars](https://img.shields.io/github/stars/dev-local-knowledge-engine/dev-local-knowledge-engine.svg?style=social)](https://github.com/dev-local-knowledge-engine/dev-local-knowledge-engine)

**dev-local-knowledge-engine**

An offline-first Retrieval-Augmented Generation (RAG) system designed to index your local codebase and documentation. It enables secure, private Q&A and context-aware assistance without any cloud dependency, ensuring your sensitive intellectual property never leaves your machine.

## 🚀 Features

- **🔒 Privacy-First Architecture**: All data processing, embedding, and storage occur locally. No API keys or cloud services required.
- **⚡ High-Performance RAG**: Built on `llama-index` with `chromadb` for efficient vector storage and semantic search.
- **🛡️ Enterprise Security**: Encrypts local storage and manages granular access permissions via `SecurityModule`.
- **🖥️ Dual Interface**: Access via CLI for automation/scripting or through a built-in `WebDashboard` for interactive chat.
- **📄 Universal Format Support**: Intelligently parses `.py`, `.js`, `.md`, `.txt`, and configuration files via `FileParser`.
- **🔗 Database Abstraction**: Uses `sqlalchemy` and `pydantic` for robust data management and validation.

## 📦 Installation

Ensure you have Python 3.9 or higher installed. Create a virtual environment and install the package from PyPI:

```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

pip install dev-local-knowledge-engine
```

*Note: For GPU acceleration during embedding, ensure PyTorch is installed prior to installation.*

## ⚡ Quick Start

Get up and running in less than 5 minutes. This example demonstrates how to initialize the engine, index a specific repository, and run a query.

```python
from dev_local_knowledge_engine import KnowledgeEngine
from dev_local_knowledge_engine.cli import initialize, query

# 1. Initialize the engine (creates local storage directory)
engine = KnowledgeEngine()
engine.initialize(storage_path="./.dk_storage")

# 2. Index your local project
print("Starting Indexing...")
engine.index_local_repo(
    path="./my-super-secure-project",
    recursive=True,
    exclude_dirs=["__pycache__", "node_modules"]
)

# 3. Ask a question
result = engine.query("How is the authentication logic implemented?")
print(f"Context: {result.context}")
print(f"Answer: {result.response}")
```

## 📖 Usage

### Command Line Interface (CLI)

You can manage your knowledge base directly from the terminal.

```bash
# Initialize the storage directory
dk init

# Index a specific directory
dk index ./src/backend --exclude .venv

# Start the local web dashboard
dk web --port 8000
# Open http://localhost:8000 in your browser
```

### Python SDK Usage

For more granular control within your applications:

```python
from dev_local_knowledge_engine import KnowledgeEngine
from dev_local_knowledge_engine.security import SecurityModule

# Setup encryption for sensitive storage
sec = SecurityModule(key_path="./.secrets/master_key")
engine = KnowledgeEngine(security=sec)

# Query with specific context filters
query = engine.get_query_engine()
response = query.query(
    "Explain the error handling in the API routes",
    metadata_filters={"file_type": ".py"}
)

print(response.source_nodes)
```

### Web Dashboard

The `