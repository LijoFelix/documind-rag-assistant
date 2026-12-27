import os
import hashlib
from pathlib import Path

import chromadb
import streamlit as st
from dotenv import load_dotenv
from google import genai
from pypdf import PdfReader
from sentence_transformers import SentenceTransformer

load_dotenv()
st.set_page_config(page_title="DocuMind RAG", page_icon="📚", layout="wide")

DB_DIR = Path("chroma_db")
COLLECTION_NAME = "document_knowledge"
EMBEDDING_MODEL = "all-MiniLM-L6-v2"
CHUNK_SIZE = 700
CHUNK_OVERLAP = 120

@st.cache_resource
def get_embedder():
    return SentenceTransformer(EMBEDDING_MODEL)

@st.cache_resource
def get_collection():
    client = chromadb.PersistentClient(path=str(DB_DIR))
    return client.get_or_create_collection(
        name=COLLECTION_NAME,
        metadata={"hnsw:space": "cosine"}
    )

def extract_text(file):
    suffix = Path(file.name).suffix.lower()
    if suffix == ".pdf":
        reader = PdfReader(file)
        pages = []
        for i, page in enumerate(reader.pages, start=1):
            text = page.extract_text() or ""
            if text.strip():
                pages.append(f"[Source: {file.name}, page {i}]\n{text}")
        return "\n\n".join(pages)
    return file.getvalue().decode("utf-8", errors="ignore")

def chunk_text(text, chunk_size=CHUNK_SIZE, overlap=CHUNK_OVERLAP):
    # Word-based chunks keep this starter implementation easy to inspect.
    words = text.split()
    chunks = []
    start = 0
    while start < len(words):
        end = min(start + chunk_size, len(words))
        chunk = " ".join(words[start:end]).strip()
        if len(chunk) > 80:
            chunks.append(chunk)
        if end == len(words):
            break
        start = end - overlap
    return chunks

def ingest_files(uploaded_files):
    collection = get_collection()
    embedder = get_embedder()
    total = 0
    for file in uploaded_files:
        text = extract_text(file)
        chunks = chunk_text(text)
        if not chunks:
            continue
        embeddings = embedder.encode(chunks, normalize_embeddings=True).tolist()
        ids = [f"{Path(file.name).stem}-{i}-{hashlib.sha256(chunks[i].encode('utf-8')).hexdigest()[:12]}" for i in range(len(chunks))]
        metadatas = [{"source": file.name, "chunk": i + 1} for i in range(len(chunks))]
        # Upsert makes repeated uploads of the same file/chunks safe.
        collection.upsert(ids=ids, documents=chunks, embeddings=embeddings, metadatas=metadatas)
        total += len(chunks)
    return total

def retrieve(question, top_k=4):
    collection = get_collection()
    if collection.count() == 0:
        return []
    query_embedding = get_embedder().encode([question], normalize_embeddings=True).tolist()
    result = collection.query(
        query_embeddings=query_embedding,
        n_results=min(top_k, collection.count()),
        include=["documents", "metadatas", "distances"]
    )
    hits = []
    for doc, meta, distance in zip(result["documents"][0], result["metadatas"][0], result["distances"][0]):
        hits.append({"text": doc, "source": meta.get("source", "Unknown"),
                     "chunk": meta.get("chunk", "?"), "distance": distance})
    return hits

def generate_answer(question, hits, api_key, model_name):
    client = genai.Client(api_key=api_key)
    context = "\n\n---\n\n".join(
        f"Source: {h['source']} (chunk {h['chunk']})\n{h['text']}" for h in hits
    )
    prompt = f"""You are a careful document question-answering assistant.
Answer using ONLY the supplied context. If the context does not contain the answer,
say: "I couldn't find that information in the uploaded documents."
Do not fill gaps with outside knowledge. Cite the source filename and chunk number
for factual claims. Be clear and concise.

CONTEXT:
{context}

QUESTION:
{question}

ANSWER:"""
    response = client.models.generate_content(model=model_name, contents=prompt)
    return response.text or "The model returned an empty response."

st.title("📚 DocuMind — Ask your documents")
st.write("Upload PDFs or Markdown/text files, index them locally, and ask questions grounded in your documents.")

with st.sidebar:
    st.header("⚙️ Settings")
    api_key = st.text_input("Gemini API key", value=os.getenv("GEMINI_API_KEY", ""), type="password")
    model_name = st.text_input("Gemini model", value=os.getenv("GEMINI_MODEL", "gemini-2.5-flash"))
    top_k = st.slider("Retrieved chunks", 1, 8, 4)
    st.caption("Embeddings and ChromaDB run locally. Your Gemini key is used only for answer generation.")
    if st.button("Clear indexed database", type="secondary"):
        client = chromadb.PersistentClient(path=str(DB_DIR))
        try:
            client.delete_collection(COLLECTION_NAME)
        except Exception:
            pass
        st.cache_resource.clear()
        st.success("Local index cleared. Refresh the page to continue.")

tab_upload, tab_ask, tab_test = st.tabs(["1. Upload & index", "2. Ask questions", "3. RAG proof"])

with tab_upload:
    st.subheader("Add your document set")
    uploads = st.file_uploader(
        "Choose PDF, TXT, or Markdown files",
        type=["pdf", "txt", "md"],
        accept_multiple_files=True
    )
    st.caption(f"Chunking: {CHUNK_SIZE} words per chunk with {CHUNK_OVERLAP} words overlap.")
    if st.button("Index documents", type="primary", disabled=not uploads):
        with st.spinner("Extracting text, creating embeddings, and saving to ChromaDB..."):
            try:
                count = ingest_files(uploads)
                st.success(f"Indexed {count} chunks. You can now ask questions.")
            except Exception as exc:
                st.error(f"Indexing failed: {exc}")
    try:
        st.metric("Chunks currently stored", get_collection().count())
    except Exception:
        st.info("The local vector database will be created when you index documents.")

with tab_ask:
    st.subheader("Ask a question")
    question = st.text_input("Your question", placeholder="What does the document say about ...?")
    if st.button("Search and answer", type="primary", disabled=not question.strip()):
        hits = retrieve(question, top_k=top_k)
        if not hits:
            st.warning("No indexed chunks found. Upload and index documents first.")
        else:
            st.markdown("#### Retrieved context")
            for i, hit in enumerate(hits, start=1):
                with st.expander(f"{i}. {hit['source']} — chunk {hit['chunk']} (distance: {hit['distance']:.3f})"):
                    st.write(hit["text"])
            if not api_key:
                st.warning("Add your Gemini API key in the sidebar to generate an answer. Retrieval above is working.")
            else:
                with st.spinner("Generating an answer from retrieved context..."):
                    try:
                        answer = generate_answer(question, hits, api_key, model_name)
                        st.markdown("#### Answer")
                        st.write(answer)
                    except Exception as exc:
                        st.error(f"Generation failed: {exc}")

with tab_test:
    st.subheader("Show the difference: with RAG vs without RAG")
    st.write("Use the sample document's private test question below. A plain model has not been given this project-specific information.")
    test_question = "What is the internal pilot code name and the exact weekly review day stated in the sample operations brief?"
    st.code(test_question)
    st.info("Expected document-grounded answer: pilot code name **ORBIT-17**; weekly review day **Thursday**. These values are deliberately specific to sample_docs/operations_brief.md.")
    st.write("1. Ask a plain LLM without attaching the document: it should not reliably know these private values.")
    st.write("2. Index the sample documents, ask the same question in the Ask tab, and verify the answer cites operations_brief.md.")
    st.caption("For a fair demo, record the plain-model response and the RAG response in your README. Do not claim a test passed until you run it.")

st.divider()
st.caption("Tip: Start with the included sample_docs, then add your own course notes, manuals, or PDFs.")
