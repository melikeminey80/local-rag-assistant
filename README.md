# 📚 Local RAG Assistant

A fully local Retrieval-Augmented Generation (RAG) application for asking questions about PDF documents.

Users can upload multiple PDFs, process them locally, and ask questions through a Streamlit chat interface. The system retrieves relevant document chunks using semantic similarity and generates grounded answers with a local language model.

## ✨ Features

- PDF upload and automatic processing
- Multi-document retrieval
- Text chunking with overlap
- Local embedding generation
- Semantic search using cosine similarity
- SQLite-based storage
- Local LLM answer generation
- Source, chunk, and similarity score display
- Streamlit chat interface

## 🛠️ Tech Stack

- Python
- Microsoft Foundry Local
- Phi-4 Mini
- Qwen3 Embedding 0.6B
- SQLite
- Streamlit
- PyPDF

## 🧠 RAG Pipeline

```text
PDF Documents
      ↓
Text Extraction
      ↓
Chunking
      ↓
Embeddings
      ↓
SQLite
      ↓
User Question
      ↓
Query Embedding
      ↓
Cosine Similarity Search
      ↓
Top Relevant Chunks
      ↓
Phi-4 Mini
      ↓
Grounded Answer + Sources
```

## 🚀 Run the Application

Install the dependencies:

```bash
pip install -r requirements.txt
```

Run the Streamlit application:

```bash
streamlit run streamlit_app.py
```

> Microsoft Foundry Local must be installed and available on the machine.

Upload a PDF from the sidebar, click **Process Document**, and start asking questions.

## 🔒 Local-First

PDF processing, embeddings, retrieval, and LLM inference run locally. Uploaded PDFs and the generated SQLite database are excluded from version control.