
import os
import re
import ollama
import numpy as np
import streamlit as st

EMBED_MODEL = "nomic-embed-text"


def get_provider():
    try:
        return st.secrets.get(
            "AI_PROVIDER",
            os.getenv("AI_PROVIDER", "ollama")
        ).lower()
    except Exception:
        return os.getenv("AI_PROVIDER", "ollama").lower()


def split_into_chunks(text, chunk_size=1000, overlap=150):
    if not text or not text.strip():
        return []

    chunks = []
    start = 0
    step = chunk_size - overlap

    while start < len(text):
        chunk = text[start:start + chunk_size].strip()

        if chunk:
            chunks.append(chunk)

        start += step

    return chunks


def tokenize(text):
    return set(re.findall(r"\b[a-zA-Z0-9]+\b", text.lower()))


def create_embeddings(chunks):
    if not chunks:
        return []

    provider = get_provider()

    # Cloud mode: lightweight keyword retrieval
    if provider == "gemini":
        return [list(tokenize(chunk)) for chunk in chunks]

    # Local mode: Ollama vector embeddings
    response = ollama.embed(
        model=EMBED_MODEL,
        input=chunks
    )

    return response["embeddings"]


def retrieve_relevant_context(
    question,
    chunks,
    embeddings,
    top_k=4
):
    if not chunks or not embeddings:
        return "No document context available."

    provider = get_provider()

    # Cloud mode: keyword-based retrieval
    if provider == "gemini":
        question_words = tokenize(question)

        if not question_words:
            return "\n\n".join(chunks[:top_k])

        scores = []

        for chunk in chunks:
            chunk_words = tokenize(chunk)

            common_words = question_words.intersection(
                chunk_words
            )

            score = len(common_words) / len(question_words)
            scores.append(score)

        best_indices = sorted(
            range(len(scores)),
            key=lambda i: scores[i],
            reverse=True
        )[:top_k]

        selected_chunks = [
            chunks[i]
            for i in best_indices
            if scores[i] > 0
        ]

        if not selected_chunks:
            return "No relevant information found in the document."

        return "\n\n".join(selected_chunks)

    # Local mode: vector similarity using Nomic
    question_response = ollama.embed(
        model=EMBED_MODEL,
        input=question
    )

    question_vector = np.array(
        question_response["embeddings"][0],
        dtype=float
    )

    chunk_vectors = np.array(embeddings, dtype=float)

    question_norm = np.linalg.norm(question_vector)
    chunk_norms = np.linalg.norm(chunk_vectors, axis=1)

    denominator = chunk_norms * question_norm

    similarities = np.divide(
        chunk_vectors @ question_vector,
        denominator,
        out=np.zeros(len(chunks)),
        where=denominator != 0
    )

    best_indices = np.argsort(similarities)[::-1][:top_k]

    selected_chunks = [
        chunks[index]
        for index in best_indices
        if similarities[index] > 0
    ]

    if not selected_chunks:
        return "No relevant information found in the document."

    return "\n\n".join(selected_chunks)
