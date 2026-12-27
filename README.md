# 📚 DocuMind – AI-Powered Document RAG Assistant

An AI-powered document question-answering system built using **Retrieval-Augmented Generation (RAG)**. DocuMind allows users to upload documents and ask questions, generating context-aware answers based on the uploaded content.

## 🚀 Features

- 📄 Upload PDF, TXT, and Markdown documents.
- ✂️ Automatic text extraction and chunking.
- 🧠 Generate text embeddings using Sentence Transformers.
- 🗄️ Store and manage vector embeddings using ChromaDB.
- 🔍 Semantic search to retrieve relevant document content.
- 🤖 Generate AI-powered answers using Google Gemini.
- 📌 Display retrieved context and source references.
- 🔒 Local document indexing and storage.

## 🛠️ Technology Stack

| Technology | Purpose |
|---|---|
| Python | Backend programming |
| Streamlit | User interface |
| Sentence Transformers | Text embeddings |
| ChromaDB | Vector database |
| Google Gemini API | AI answer generation |
| PyPDF | PDF text extraction |

## 🏗️ System Architecture

```text
          User
           |
           v
     Upload Documents
           |
           v
      Text Extraction
           |
           v
       Text Chunking
           |
           v
   Sentence Transformers
           |
           v
       ChromaDB
           |
           v
      User Question
           |
           v
      Semantic Search
           |
           v
   Relevant Context Retrieval
           |
           v
       Gemini API
           |
           v
    Contextual Answer
```

## ⚙️ Installation and Setup

### 1. Clone the repository

```bash
git clone https://github.com/LijoFelix/documind-rag-assistant.git
cd documind-rag-assistant
```

### 2. Create a virtual environment

```bash
python -m venv .venv
```

Activate it on Windows:

```powershell
.venv\Scripts\activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure Gemini API

Copy `.env.example` to `.env` and add your Gemini API key:

```env
GEMINI_API_KEY=your_api_key_here
GEMINI_MODEL=your_available_gemini_model
```

Get an API key from [Google AI Studio](https://aistudio.google.com/apikey).

Keep your `.env` file private. Never upload API keys to GitHub.

### 5. Run the application

```bash
streamlit run app.py
```

Open the local URL displayed in your terminal.

## 🧪 Sample Testing

The project includes sample documents in the `sample_docs/` folder.

**Sample Question:**

What is the internal pilot code name and the exact weekly review day stated in the sample operations brief?

**Expected Answer:**
- Pilot Code Name: ORBIT-17
- Weekly Review Day: Thursday

## 📂 Project Structure

```text
documind-rag-assistant/
│
├── app.py
├── requirements.txt
├── README.md
├── .env.example
├── .gitignore
│
└── sample_docs/
    ├── operations_brief.md
    ├── python_data_workflows.md
    ├── rag_fundamentals.md
    └── vector_search_guide.md
```

## 🎯 Project Objective

The objective of DocuMind is to demonstrate how Retrieval-Augmented Generation can make document-based information retrieval more accurate and useful by combining semantic search with large language models.

## 🔮 Future Enhancements

- Support for multiple document formats.
- Conversation history and follow-up questions.
- Improved document filtering and retrieval.
- User authentication.
- Cloud deployment.
- Advanced RAG evaluation.

## 👨‍💻 Developer

**Lijo Felix**

- GitHub: [@LijoFelix](https://github.com/LijoFelix)
- Portfolio: [My Portfolio](https://lijofelix.github.io/my-portfolio/)
- LinkedIn: [Connect with me](https://linkedin.com/in/lijofelix/)

---

⭐ If you find this project useful, consider giving it a star!

**Built with Python, RAG, and Generative AI.**