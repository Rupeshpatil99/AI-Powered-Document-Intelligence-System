
import ollama

MODEL = "qwen2.5:3b"


def chat_with_document(
    document_text,
    question,
    chat_history=None,
    retrieved_context=None
):
    """
    Answer questions using retrieved document context
    and previous conversation messages.
    """

    context = retrieved_context or document_text[:15000]

    messages = [
        {
            "role": "system",
            "content": (
                "You are an intelligent Document AI assistant. "
                "Answer using only the supplied document context. "
                "Do not invent information. "
                "If the answer is not present, say: "
                "Information not found in the document."
            )
        },
        {
            "role": "user",
            "content": (
                "Relevant document sections:\n\n" + context
            )
        }
    ]

    if chat_history:
        for chat in chat_history:
            if chat.get("role") in ["user", "assistant"]:
                messages.append({
                    "role": chat["role"],
                    "content": chat["content"]
                })

    messages.append({
        "role": "user",
        "content": question
    })

    try:
        response = ollama.chat(
            model=MODEL,
            messages=messages
        )

        return response["message"]["content"]

    except Exception as e:
        raise RuntimeError(f"AI chat failed: {e}")
