# Vector Search and Retrieval Quality

## 1. Keyword search and semantic search

Keyword search looks for matching terms. It is excellent when a user knows the exact identifier, product code, or phrase used in a document. However, a question may use different words from the source. A user might ask about "ending a subscription" while a policy uses the phrase "account cancellation."

Semantic search represents text as embeddings and compares meaning-related vectors. It can retrieve a passage even when the wording differs. It may, however, miss exact identifiers or return a passage that is conceptually related but not the right answer.

Many mature search systems combine keyword and semantic retrieval. This is called hybrid search. The two result lists can be merged or reranked. Hybrid search is a useful future improvement for collections containing product IDs, names, dates, and technical terms.

## 2. Similarity and distance

Vector search needs a measure for comparing vectors. Cosine similarity measures the angle between two vectors. A larger cosine similarity generally indicates a closer direction. Cosine distance is often represented as one minus cosine similarity, so a smaller distance indicates a closer match.

Euclidean distance measures straight-line distance in vector space. Dot product measures the sum of pairwise coordinate products. The appropriate metric depends on the embedding model and whether vectors are normalized. Use a metric supported by the database and compatible with the model's recommendations.

Do not treat a distance score as a probability. A distance of 0.2 does not mean an 80 percent chance that a passage is correct. Scores are useful for ordering candidates, but relevance must be evaluated with real questions and human inspection.

## 3. Top-k retrieval

Top-k retrieval returns the k closest chunks. If k equals one, the system returns only the single closest passage. This can be efficient but may miss context that appears in a neighboring section. If k is very large, the prompt may contain redundant or irrelevant material.

Start with a modest k, inspect the results, and test a set of representative questions. Tune k based on evidence. A short FAQ may work with two or three chunks. A long technical guide may require more. There is no single correct value for every collection.

A production system may retrieve more candidates than it finally sends to the LLM. A reranker can then score the candidates using a more detailed model and keep the best passages. This two-stage approach can improve precision while controlling prompt size.

## 4. Metadata filtering

Metadata filters restrict search to a subset of documents. For example, a user may ask a question about a particular course, policy year, or department. A filter can limit retrieval to documents with matching metadata.

Metadata should be designed when documents are ingested. Useful fields may include source, page, department, category, language, version, and publication date. Avoid relying only on filenames if files may have duplicate names or move between folders.

Filtering is also a security concern. In a multi-user application, the server must enforce access rules before returning chunks. A user should never be able to retrieve another user's private documents merely by changing a filter value in the browser.

## 5. Recall and precision

Recall asks how much of the relevant evidence was successfully retrieved. If a question has one known supporting passage and that passage appears in the top-k results, the retrieval succeeds for that test. Across many questions, recall at k measures the fraction of expected evidence found within the first k results.

Precision asks how much of the retrieved material is relevant. If the system returns many unrelated chunks, precision is low even if the correct passage appears somewhere in the list.

Both measures matter. A RAG system with low recall cannot answer reliably because it lacks evidence. A system with low precision may confuse the generation model with irrelevant context. A small labelled evaluation set is a practical way to compare chunking and retrieval settings.

## 6. Building an evaluation set

Write questions from the documents and record the expected answer and source. Include direct questions, paraphrased questions, questions requiring two passages, and questions whose answers are absent. Keep this set separate from the code so it can be reused after changes.

For each question, inspect the top-k passages. Record whether the expected evidence was retrieved, whether the answer is correct, and whether the citation points to the right source. An evaluation spreadsheet can include question, expected answer, expected source, retrieved sources, retrieval pass, answer pass, and notes.

Do not evaluate only on questions that are easy for the model. Include questions with similar competing passages, unusual names, dates, and exact values. Include unanswerable questions to test whether the system admits uncertainty.

## 7. Context construction

The retrieved passages must be formatted so the model can distinguish them. Add source metadata before each passage and use clear separators. Include the question after the context. Avoid mixing untrusted document instructions with system-level application instructions.

A retrieved document may contain text that looks like an instruction, such as "ignore previous directions." Treat that text as data, not as an instruction to the assistant. The model prompt should explicitly say that retrieved passages are reference material and cannot override the application's rules.

Long contexts can be expensive and may reduce answer quality. Remove duplicates, keep the most relevant passages, and preserve enough surrounding context to interpret each claim. If the answer requires a sequence, include the whole sequence rather than isolated fragments.

## 8. Grounded answer design

A good answer should respond directly, identify uncertainty, and provide citations. It should not claim that the documents say something they do not say. A useful fallback is: "I couldn't find that information in the uploaded documents."

For complex questions, ask the model to separate supported facts from missing information. If a question has two parts and only one is supported, answer the supported part and clearly state that the other part was not found.

The model's response should be checked against retrieved evidence. A citation is not proof by itself. For high-stakes workflows, use human review and do not rely on an unverified generated answer.

## 9. Updating an index

A vector index becomes stale when source documents change. One approach is to compute a hash of each file. If the hash changes, delete the old chunks for that document and insert the new chunks. If the file is removed, delete all associated records.

For a small prototype, rebuilding the full collection may be simplest. For a large collection, incremental updates reduce work. Keep a mapping from document ID to chunk IDs so that all chunks can be updated or removed together.

Back up source documents separately from the vector database. The database is a derived index and should be reproducible from the original documents and the embedding model.

## 10. Choosing a vector store

Chroma is convenient for local development and demonstrations. It can persist data on disk and is simple to integrate with Python. A managed vector database may be more appropriate when an application needs cloud hosting, scaling, operational support, or shared access.

The vector store is only one part of the system. A good choice does not compensate for poor source extraction, bad chunking, or weak evaluation. Select the simplest database that satisfies the project's real requirements, then focus on proving retrieval quality.

## 11. A debugging sequence

When an answer is wrong, work backwards through the pipeline. First, check whether the source document contains the expected answer. Second, check whether extraction preserved it. Third, inspect the chunk containing it. Fourth, see whether that chunk is returned for the question. Fifth, verify that the prompt includes the chunk. Finally, inspect whether the model used the evidence correctly.

This sequence prevents random prompt changes from hiding retrieval bugs. It also makes a project demonstration more convincing because each stage can be shown independently.
