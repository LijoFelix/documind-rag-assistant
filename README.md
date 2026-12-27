# DocuMind — PDF & Document RAG Assistant

A beginner-friendly Retrieval-Augmented Generation (RAG) application. It reads your documents, splits them into overlapping chunks, creates local embeddings, stores them in ChromaDB, retrieves relevant passages for a question, and asks Gemini to answer using those passages only.

## Features

- Upload PDF, TXT, and Markdown documents.
- Extract PDF text with page references.
- Split text into 700-word chunks with 120-word overlap.
- Create embeddings with `sentence-transformers/all-MiniLM-L6-v2`.
- Store and search vectors in a persistent local ChromaDB collection.
- Display retrieved chunks before generation so retrieval can be inspected.
- Generate grounded answers with Gemini.
- Includes sample documents and a document-only test question.

## Architecture

```text
PDF / TXT / Markdown
        |
        v
 Text extraction
        |
        v
 Chunking (700 words, 120 overlap)
        |
        v
 Sentence Transformers embeddings
        |
        v
 ChromaDB (local vector database)
        |
 User question
        |
        v
 Question embedding -> top-k retrieval
        |
        v
 Retrieved chunks + question
        |
        v
 Gemini LLM
        |
        v
 Grounded answer with source references
```

## Requirements

- Python 3.10 or newer
- Internet connection for first-time package/model downloads and Gemini calls
- Gemini API key for answer generation (retrieval works without it)

## Run locally (Windows)

1. Download or clone this repository.
2. Open the project folder in VS Code.
3. Open the terminal and create a virtual environment:

   ```bash
   python -m venv .venv
   .venv\Scripts\activate
   ```

4. Install dependencies:

   ```bash
   pip install -r requirements.txt
   ```

5. Copy `.env.example` to `.env` and add your Gemini API key:

   ```env
   GEMINI_API_KEY=your_real_key
   GEMINI_MODEL=gemini-2.5-flash
   ```

   Get a key from [Google AI Studio](https://aistudio.google.com/app/apikey). Never commit `.env` or publish your API key.

6. Start the application:

   ```bash
   streamlit run app.py
   ```

7. Open the local URL shown in the terminal (usually `http://localhost:8501`).

## First test

1. Open **Upload & index**.
2. Upload every file in `sample_docs/`.
3. Click **Index documents** and wait for the chunk count.
4. Open **Ask questions** and ask:

   > What is the internal pilot code name and the exact weekly review day stated in the sample operations brief?

5. Inspect the retrieved chunks. The answer should state **ORBIT-17** and **Thursday**, citing `operations_brief.md`.
6. Try asking something not covered by the documents. The app's prompt instructs Gemini to say it cannot find the information.

## With RAG vs. without RAG

Use this exact test for your milestone demonstration:

**Question:** What is the internal pilot code name and the exact weekly review day stated in the sample operations brief?

| Test | Expected result |
|---|---|
| Plain LLM, no document or retrieval | Cannot reliably know these project-specific values |
| This RAG app, with sample documents indexed | ORBIT-17; Thursday, grounded in `operations_brief.md` |

**Important:** Run both tests yourself and paste your actual outputs/screenshots here before submission. The table describes the expected outcome; it is not a claim that the tests have already been executed.

## Project structure

```text
document-rag-assistant/
├── app.py
├── requirements.txt
├── .env.example
├── .gitignore
├── README.md
└── sample_docs/
    ├── rag_fundamentals.md
    ├── python_data_workflows.md
    ├── vector_search_guide.md
    └── operations_brief.md
```

## How retrieval works

- The same embedding model converts document chunks and the user's question into vectors.
- ChromaDB compares the question vector with stored vectors using cosine distance.
- The app retrieves the closest `top_k` chunks (default 4).
- The retrieved text is placed in the Gemini prompt as context.
- The prompt tells Gemini to answer only from that context and identify source chunks.

A smaller distance generally means a closer vector match; it is a similarity signal, not proof that a passage answers the question. Always inspect the retrieved passages.

## Limitations and improvements

- Current chunking is word-based for clarity; production systems should consider token-aware or heading-aware chunking.
- PDF extraction works best with text-based PDFs. Scanned PDFs need OCR.
- The sample app uses one local Chroma collection. For multiple users, add document ownership and access controls.
- Similarity retrieval can miss relevant passages. Consider metadata filters, hybrid keyword/vector search, reranking, and retrieval evaluation.
- The model may still make mistakes. Keep the source context visible and verify important answers.
- For large or sensitive documents, review the data handling terms of the LLM provider before sending retrieved text.

## Tech stack

Python · Streamlit · ChromaDB · Sentence Transformers · PyPDF · Gemini API

## AI usage declaration

This project uses AI assistance for development. Before submitting, review the code, run the project, and make sure you can explain the document ingestion, chunking, embeddings, vector storage, retrieval, and grounded generation steps. Select the declaration that truthfully matches your work.
