
import os
import ollama
import streamlit as st
from google import genai


LOCAL_MODEL = "qwen2.5:3b"
GEMINI_MODEL = "gemini-3.5-flash-lite"


def get_setting(key, default=None):
    """Read configuration from Streamlit Secrets or environment."""
    try:
        return st.secrets.get(key, os.getenv(key, default))
    except Exception:
        return os.getenv(key, default)


def chat_with_document(
    document_text,
    question,
    chat_history=None,
    retrieved_context=None
):
    """
    Answer document questions using Ollama locally
    or Gemini in cloud deployment.
    """

    provider = get_setting("AI_PROVIDER", "ollama").lower()

    context = retrieved_context or document_text[:15000]

    system_prompt = """
You are an intelligent Document AI assistant.

Answer using only the supplied document context.
Do not invent information.

If the answer is not present, say:
Information not found in the document.
"""

    history_text = ""

    if chat_history:
        for chat in chat_history:
            role = chat.get("role")

            if role in ["user", "assistant"]:
                history_text += (
                    f"\n{role.upper()}: {chat.get('content', '')}\n"
                )

    prompt = f"""
{system_prompt}

DOCUMENT CONTEXT:
{context}

PREVIOUS CONVERSATION:
{history_text}

CURRENT QUESTION:
{question}

Provide a clear and accurate answer.
"""

    try:
        if provider == "ollama":
            response = ollama.chat(
                model=LOCAL_MODEL,
                messages=[
                    {"role": "user", "content": prompt}
                ]
            )

            return response["message"]["content"]

        elif provider == "gemini":
            api_key = get_setting("GEMINI_API_KEY")

            if not api_key:
                raise ValueError(
                    "GEMINI_API_KEY is missing from Streamlit Secrets."
                )

            client = genai.Client(api_key=api_key)

            response = client.models.generate_content(
                model=get_setting("GEMINI_MODEL", GEMINI_MODEL),
                contents=prompt
            )

            if not response.text:
                raise ValueError("Gemini returned an empty response.")

            return response.text

        else:
            raise ValueError(
                f"Unsupported AI provider: {provider}"
            )

    except Exception as e:
        raise RuntimeError(f"AI chat failed: {e}")
