# Python Data Workflows for Document Applications

## 1. Organizing a small Python project

A Python project becomes easier to understand when source code, configuration, data, and generated files have separate locations. A simple application might keep its Streamlit entry point in `app.py`, dependencies in `requirements.txt`, example configuration in `.env.example`, and source documents in a `sample_docs` folder. Generated indexes and local secrets should not be committed.

A virtual environment isolates project dependencies from other Python projects. On Windows, create one with `python -m venv .venv` and activate it with `.venv\Scripts\activate`. On macOS or Linux, activation usually uses `source .venv/bin/activate`. Install project dependencies with `pip install -r requirements.txt`.

A dependency file makes setup repeatable. For a production application, pin tested versions or use a lock file. When a package is upgraded, run the application's tests because APIs and behavior can change.

## 2. Reading uploaded files

A web application should not assume every uploaded file is valid text. It should inspect the filename extension, limit accepted formats, and handle decoding errors. Text files may use different encodings. PDFs may be encrypted, malformed, scanned, or unusually structured.

For a PDF, a parser typically exposes pages. Extract each page separately so that the application can preserve page metadata. A useful extracted passage can be labelled with the filename and page number before chunking. This makes it easier to identify where an answer originated.

For Markdown and plain text, UTF-8 is a common default. Decoding with a replacement strategy avoids crashing on a few invalid byte sequences, but it may replace characters. If exact text matters, report decoding problems rather than silently accepting damaged content.

Uploaded files should be treated as untrusted input. Avoid executing uploaded code or interpreting file content as application instructions. Set sensible file-size limits in a public deployment and consider scanning files where appropriate.

## 3. Text normalization

Normalization can improve search consistency, but aggressive cleanup can destroy meaning. Removing repeated whitespace is usually safe. Removing punctuation, numbers, or section labels may damage technical content. In legal or technical documents, a small punctuation mark or version number can change the meaning.

A basic cleanup step can replace repeated whitespace with a single space while preserving paragraph breaks. Keep the original extracted text available for debugging. When a search result looks wrong, compare the indexed chunk with the original source.

## 4. Chunking with overlap

A simple word-based chunker first splits text into words. It then takes a window of a fixed size and advances by the window size minus the overlap. For example, with a 700-word window and 120-word overlap, the next chunk starts 580 words after the previous start.

Overlap provides continuity near boundaries. It also means some words are stored more than once. If overlap is too high, the index grows and retrieval may return nearly identical chunks. If it is too low, a question may retrieve only half of a relevant explanation.

A robust chunker should avoid empty chunks and should handle short documents. It should also stop after the final chunk to prevent an infinite loop. This project uses a straightforward implementation that checks whether the end of the word list has been reached before continuing.

## 5. Metadata and identifiers

Metadata is structured information associated with a document chunk. Examples include source filename, page number, section title, document type, and chunk index. It should be stored alongside the text so that search results can be explained.

Identifiers should be deterministic where possible. A simple identifier can combine a normalized filename, chunk position, and a content hash. If the source changes, the identifier strategy should make it possible to update or remove the old record. In a multi-document application, filenames alone may not be unique; consider a document ID or source path.

Never store API secrets as document metadata. Keep credentials in environment variables or a secrets manager. A `.env` file is convenient for local development but must be excluded from version control.

## 6. Error handling and user feedback

A helpful application tells the user what happened. If there are no indexed documents, show a clear message. If a PDF contains no extractable text, report that it may be scanned or empty. If an API request fails, show a safe error message without printing secrets.

Long-running work should provide progress feedback. Embedding a large document collection can take time, especially when the embedding model is downloaded or run for the first time. A spinner or progress bar reassures the user that the application is working.

Avoid catching every exception and silently continuing. During development, surface enough detail to diagnose the problem. In a deployed service, log technical details securely and show a concise message to the user.

## 7. Testing the workflow

Test individual stages before testing the whole application. A text extraction test should confirm that a known sentence appears in the extracted output. A chunking test should check chunk count, approximate size, overlap, and preservation of important headings. An embedding test should confirm that the number of vectors matches the number of chunks.

A retrieval test should use a question whose answer is present in a known document. Inspect the returned text and metadata. Do not judge retrieval only by the final generated answer: the LLM may sometimes guess correctly even when retrieval failed.

A generation test should provide a small, fixed context and ask a question answered by that context. Then ask a question not answered by it. The model should answer the first and abstain on the second. Repeat tests after changing the embedding model, chunk size, or prompt.

## 8. Streamlit interface design

Streamlit is useful for quickly building data applications in Python. Widgets such as file uploaders, text inputs, sliders, tabs, and expanders can expose the main stages without requiring a separate frontend framework.

A good RAG interface makes the process visible. A user should be able to upload documents, see whether indexing completed, ask a question, inspect retrieved evidence, and read the generated answer. Showing retrieved passages is particularly valuable for learning and debugging.

Do not put all processing into a single opaque button if the purpose is to demonstrate the architecture. Separate upload/indexing from question answering so that users can understand when the vector store is updated and when retrieval runs.

## 9. Reproducibility and Git

A public repository should include source code, dependency instructions, sample non-sensitive documents, and a README. It should not include a virtual environment, local database files, API keys, or private uploads. A `.gitignore` file helps prevent accidental commits.

A useful README explains how to install the application, configure secrets, run it, and reproduce the demonstration. Include actual screenshots and outputs only after running the application. Clearly label expected results as expected, not as completed tests.

Before publishing, inspect the files staged for commit. If a secret is committed, deleting it in a later commit is not enough because it remains in Git history. Revoke the exposed key and generate a replacement.

## 10. Operational improvements

A larger deployment may need background indexing jobs, file-size limits, authentication, per-user collections, database backups, monitoring, and rate limiting. It may also need a queue so that multiple uploads do not overload the application.

For document updates, track a content hash or version. When a file changes, remove stale chunks and insert the new ones. For deletions, remove every chunk associated with that document. This keeps retrieval aligned with the current source material.

A prototype should make these limitations visible. It is better to describe a small system accurately than to claim that it is production-ready when it has no authentication, monitoring, or access control.
