import ollama

MODEL = "qwen2.5:3b"

def check_ollama():
    try:
        response = ollama.list()

        models = [
            model.model
            for model in response.models
        ]

        if MODEL in models:
            return True, "Ollama connected. Qwen model is ready."

        return False, f"{MODEL} is not installed."

    except Exception as e:
        return False, f"Ollama connection failed: {e}"