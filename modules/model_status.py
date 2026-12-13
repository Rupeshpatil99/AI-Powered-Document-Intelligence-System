
import ollama

MODEL = "qwen2.5:3b"


def check_ollama():
    try:
        response = ollama.list()

        installed_models = []

        for item in response.models:
            model_name = getattr(item, "model", None)

            if model_name is None and isinstance(item, dict):
                model_name = item.get("model") or item.get("name")

            if model_name:
                installed_models.append(model_name)

        model_available = MODEL in installed_models

        if model_available:
            return {
                "connected": True,
                "model_available": True,
                "message": "Ollama connected. Qwen model is ready."
            }

        return {
            "connected": True,
            "model_available": False,
            "message": f"Ollama is running, but {MODEL} is not installed."
        }

    except Exception as e:
        return {
            "connected": False,
            "model_available": False,
            "message": f"Ollama connection failed: {e}"
        }
