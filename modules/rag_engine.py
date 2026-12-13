
import ollama
import numpy as np

EMBED_MODEL = "nomic-embed-text"


def split_into_chunks(text, chunk_size=1000, overlap=150):
    """
    Divide document text into smaller overlapping chunks.
    """

    if not text or not text.strip():
        return []

    chunks = []
    start = 0

    while start < len(text):
        end = start + chunk_size

        chunk = text[start:end].strip()

        if chunk:
            chunks.append(chunk)

        start += chunk_size - overlap

    return chunks


def create_embeddings(chunks):
    """
    Convert text chunks into numerical vectors.
    """

    if not chunks:
        return []

    response = ollama.embed(
        model=EMBED_MODEL,
        input=chunks
    )

    return response["embeddings"]


def retrieve_relevant_context(question, chunks, embeddings, top_k=4):
    """
    Find the document chunks most relevant to the question.
    """

    if not chunks or not embeddings:
        return "No document context available."

    question_response = ollama.embed(
        model=EMBED_MODEL,
        input=question
    )

    question_vector = np.array(
        question_response["embeddings"][0],
        dtype=float
    )

    chunk_vectors = np.array(embeddings, dtype=float)

    # Calculate cosine similarity
    question_norm = np.linalg.norm(question_vector)
    chunk_norms = np.linalg.norm(
        chunk_vectors,
        axis=1
    )

    denominator = chunk_norms * question_norm

    similarities = np.divide(
        chunk_vectors @ question_vector,
        denominator,
        out=np.zeros(len(chunks)),
        where=denominator != 0
    )

    # Select the most relevant chunks
    best_indices = np.argsort(similarities)[::-1][:top_k]

    selected_chunks = [
        chunks[index]
        for index in best_indices
        if similarities[index] > 0
    ]

    if not selected_chunks:
        return "No relevant information found in the document."

    return "\n\n".join(selected_chunks)
