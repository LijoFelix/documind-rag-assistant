# RAG Fundamentals: A Practical Guide

## 1. Why retrieval-augmented generation exists

A language model generates text from patterns learned during training and from information supplied in its current prompt. Its training data is not a live, searchable copy of every private document a user owns. It may not know a recently updated policy, a team's internal handbook, a student's lecture notes, or a product manual that was never public.

Retrieval-Augmented Generation, usually shortened to RAG, combines information retrieval with text generation. Before asking the model to answer, an application searches a selected document collection for passages related to the user's question. Those passages are added to the prompt. The model can then formulate an answer based on evidence that is present in the retrieved context.

A simple RAG system has two main phases. The indexing phase prepares documents before questions arrive. The query phase retrieves evidence and generates an answer for each question. Keeping these phases separate makes the system easier to debug: a wrong answer may come from poor extraction, poor chunking, weak embeddings, incorrect retrieval, or generation that ignores the evidence.

## 2. The indexing phase

The first step is document loading. A loader reads source files such as PDFs, text files, Markdown pages, HTML pages, or records from an approved data source. Each document should retain useful metadata. Typical metadata includes the filename, page number, section heading, URL, publication date, or access category.

Text extraction quality matters. A PDF may contain selectable text, or it may be a scan consisting only of page images. A normal PDF text parser can often extract the first kind but may return little or no text from the second. Scanned documents require optical character recognition (OCR). Tables, multi-column layouts, headers, footers, and unusual reading order can also create extraction errors. Inspect extracted text before building an index.

After extraction, long documents are split into smaller pieces called chunks. Chunking makes retrieval more precise because the database can return a relevant passage rather than an entire book. A chunk should preserve enough context to make sense on its own. If chunks are too small, important definitions and qualifications may be separated. If chunks are too large, a relevant sentence may be surrounded by unrelated material and consume more prompt space.

## 3. Chunk size and overlap

There is no universal best chunk size. The correct value depends on the document style, embedding model, question type, and context window of the generation model. A technical procedure may need a complete numbered step sequence. A glossary may work with smaller chunks. A policy section may need a heading and several paragraphs together.

Overlap repeats a small amount of text from the end of one chunk at the beginning of the next. It reduces the chance that a sentence split near a boundary loses its context. Too much overlap creates duplicated content and increases storage and retrieval noise. A useful starting experiment is several hundred tokens per chunk with a modest overlap, followed by manual inspection and retrieval tests.

This starter application uses a word-based setting of 700 words and 120 words of overlap. Words are not tokens: a tokenizer may split a long word, punctuation, or a code fragment into multiple tokens. The setting is a simple starting point, not a claim that every chunk contains exactly 700 model tokens.

Chunk boundaries should respect structure when possible. Splitting at paragraph or heading boundaries is often better than cutting at an arbitrary character count. For code, keep related functions or classes together. For tables, preserve column names with their values. For FAQs, keep each question with its answer.

## 4. Embeddings

An embedding model converts text into a numerical vector. Texts with related meanings often have vectors that are close under a chosen distance or similarity measure. This makes it possible to search by meaning rather than only by exact keyword overlap.

The document chunks are embedded during indexing. When a user asks a question, the same embedding model converts the question into a vector. The vector database compares the question vector with stored chunk vectors and returns the nearest candidates.

The embedding model used by this sample project is `all-MiniLM-L6-v2` from Sentence Transformers. It is compact and convenient for a local demonstration. It is not guaranteed to be best for every language or domain. The model used for documents and queries must be compatible; changing the embedding model generally requires rebuilding the index.

Embeddings do not understand truth in the way a human reviewer does. They represent semantic patterns learned from data. A passage can be semantically similar but still fail to answer the question. Retrieval evaluation must therefore check the actual text returned, not merely whether the database returned a result.

## 5. Vector databases

A vector database stores embeddings and supports nearest-neighbor search. Chroma can store vectors, document text, and metadata locally. This makes it useful for a small learning project because it does not require a managed cloud account.

A record commonly includes an ID, an embedding vector, the original text chunk, and metadata. The ID should be stable enough to avoid accidental duplicates when the same file is indexed more than once. Metadata can support filtering, such as searching only within a selected document or page range.

The sample app uses a persistent Chroma client and a collection named `document_knowledge`. The database files are stored in a local `chroma_db` folder. That folder is ignored by Git because it is generated data and can become large. Users should be able to recreate it by indexing the source documents.

## 6. The query phase

When a question arrives, the app embeds it and asks the vector database for the top-k nearest chunks. The value k controls how many candidates are returned. A very small k may omit useful evidence. A very large k may add irrelevant text, duplicate passages, or exceed the generation model's context budget.

The application should show retrieved chunks during development. This simple feature is valuable because it separates retrieval quality from answer quality. If the right passage is missing, changing the generation prompt will not solve the underlying retrieval problem. If the correct passage is present but the answer is wrong, the prompt, model, or context formatting may need attention.

The app then constructs a prompt containing the retrieved passages and the user's question. A grounded prompt should tell the model to use only the supplied evidence, admit when evidence is missing, and cite the source metadata. These instructions reduce unsupported claims but do not guarantee perfect behavior.

## 7. Grounding and citations

A grounded answer is supported by the retrieved documents. Citations help a reader trace claims to a source filename, page, section, or chunk. Citations are useful only when they point to the actual evidence that supports the statement. A citation attached to an unrelated passage creates false confidence.

For a stronger application, ask the model to return structured claims and source identifiers, then validate that each identifier belongs to the retrieved set. Another approach is to display the source passages next to the answer and let the user verify the evidence directly.

A RAG application should not silently invent a response when the documents do not contain the requested information. The system should say that it could not find the answer in the indexed sources. This behavior is especially important for policies, procedures, financial information, and other content where an unsupported guess can mislead a user.

## 8. Evaluating a RAG system

Evaluation should include questions with known answers. Build a small test set from the documents. For each question, record the expected source passage and a reference answer. Then inspect whether retrieval returns that passage in the top-k results.

Retrieval quality and generation quality are different measurements. Retrieval can be evaluated using recall at k: how often the expected evidence appears among the first k retrieved chunks. Generation can be checked for factual correctness, completeness, citation accuracy, and whether it abstains when evidence is missing.

A useful demonstration compares a plain language-model call with a RAG-enabled call. Choose a question that depends on a unique fact found only in the test documents. The plain model should not have been given those documents. The RAG system should retrieve the relevant passage and answer from it. Record the actual outputs rather than writing an expected result as if it had already been tested.

## 9. Common failure modes

Poor PDF extraction produces empty or scrambled text. Incorrect chunking separates a question from its answer. An embedding model that is unsuitable for the language or domain can return weak matches. A small top-k can miss evidence, while a large top-k can add noise. A prompt that does not require evidence may encourage the model to answer from general knowledge.

Duplicate indexing can also make the same passage appear several times. Stable IDs and upsert operations help control this. Stale indexes are another problem: after a source document changes, the old chunks may remain unless the application updates or rebuilds the collection.

## 10. Responsible use

Documents can contain confidential, personal, or copyrighted information. Only ingest documents that you are allowed to use. Protect API keys and never commit them to a public repository. A local vector database is not automatically encrypted or access-controlled. If the app is shared with other people, add authentication and document-level permissions before indexing private data.

The Gemini generation step sends retrieved context to the configured model provider. Review the provider's current data policies before using sensitive documents. For a classroom demonstration, use public or non-sensitive sample material.

## 11. A practical development checklist

A small RAG project is easier to complete when built in observable stages. First, extract text and print a few pages. Second, create chunks and inspect their boundaries. Third, create embeddings and save them. Fourth, run retrieval without generation and verify that the expected passage appears. Fifth, add the LLM call and require source-based answers. Finally, test an answerable question, an unanswerable question, and the same document-only question with and without retrieval.

The goal is not merely to connect a vector database to an LLM. The goal is to show that the application retrieves useful evidence and uses that evidence responsibly.
