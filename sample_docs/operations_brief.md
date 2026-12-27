# Internal Operations Brief — Sample Demonstration Document

## Document purpose

This fictional operations brief exists only to provide document-specific facts for testing the DocuMind RAG demonstration. It does not describe a real company, customer, or operational programme. The values in this brief are intentionally unique to this sample.

## Pilot overview

The internal pilot is named **ORBIT-17**. The pilot evaluates a small document support workflow for a training team. The project group wants to test whether staff can locate answers in approved reference material without manually searching several separate files.

The pilot uses a limited sample collection. It is not connected to production customer records. The team should use synthetic examples and public learning documents during the demonstration. The pilot should not ingest personal or confidential information.

## Review routine

The weekly review meeting is held on **Thursday**. The review covers ingestion errors, chunk quality, retrieval relevance, answer grounding, and any unanswered test questions. The meeting owner should bring at least three examples: one question answered correctly, one question where retrieval missed the evidence, and one question that should be declined because the documents do not contain the answer.

The weekly notes should record the date, participants, test question, expected source, retrieved source, observed answer, and follow-up action. A test should not be marked successful merely because the final answer sounds plausible. The reviewer must confirm that the retrieved passage supports the answer.

## Acceptance checks

The pilot is ready for a small classroom demonstration when all of the following checks are complete:

1. At least three non-empty source documents have been indexed.
2. The application displays the number of stored chunks.
3. A question about a known sample fact retrieves the correct source passage.
4. The generated answer includes the source filename.
5. A question not answered by the sample collection produces an explicit not-found response.
6. The README explains the difference between a plain LLM call and a RAG-enabled call.
7. No API key or private document is committed to the public repository.

## Sample test facts

The pilot code name is **ORBIT-17**. The recurring review day is **Thursday**. These two values are included here so that a learner can verify that retrieval finds this exact document and that generation uses the retrieved evidence.

A useful test question is: "What is the internal pilot code name and the exact weekly review day stated in the sample operations brief?" The expected evidence is in this document under the headings "Pilot overview" and "Review routine."

## What a plain model can and cannot know

A language model that receives only the test question and no copy of this brief has not been supplied with the private sample facts. It may guess, but a guess is not evidence. A RAG application should retrieve the relevant passages from this brief and use them to answer.

For a fair comparison, open a separate plain model conversation and ask the test question without uploading this file or providing its contents. Save the actual plain-model response. Then index this document in DocuMind and ask the identical question. Save the retrieved chunk and answer. The comparison should show both the retrieval evidence and the final answer.

## Review outcomes

If the right passage is not retrieved, check whether the file was uploaded, whether text extraction succeeded, whether the chunk was stored, and whether the question wording is sufficiently related to the source text. If the correct passage is retrieved but the answer is incorrect, inspect the prompt and the model response.

When the source does not contain an answer, the system should not invent one. It should state that the information was not found in the uploaded documents. This is a core acceptance behavior, not an optional improvement.
