
import os
import ollama
import streamlit as st

LOCAL_MODEL = "qwen2.5:3b"


def get_setting(key, default=None):
    try:
        return st.secrets.get(key, os.getenv(key, default))
    except Exception:
        return os.getenv(key, default)


def check_ollama():
    provider = get_setting("AI_PROVIDER", "ollama").lower()

    # Cloud mode: check Gemini configuration
    if provider == "gemini":
        api_key = get_setting("GEMINI_API_KEY")

        if api_key:
            return {
                "provider": "gemini",
                "connected": True,
                "model_available": True,
                "message": "Gemini API key is configured."
            }

        return {
            "provider": "gemini",
            "connected": False,
            "model_available": False,
            "message": "Gemini API key is missing from Streamlit Secrets."
        }

    # Local mode: check Ollama
    try:
        response = ollama.list()
        installed_models = [
            getattr(item, "model", None)
            for item in response.models
        ]

        if LOCAL_MODEL in installed_models:
            return {
                "provider": "ollama",
                "connected": True,
                "model_available": True,
                "message": "Ollama connected. Qwen model is ready."
            }

        return {
            "provider": "ollama",
            "connected": True,
            "model_available": False,
            "message": f"{LOCAL_MODEL} is not installed."
        }

    except Exception as e:
        return {
            "provider": "ollama",
            "connected": False,
            "model_available": False,
            "message": f"Ollama connection failed: {e}"
        }
