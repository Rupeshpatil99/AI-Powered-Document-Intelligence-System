
import ollama


MODEL = "qwen2.5:3b"


def chat_with_document(document_text, question):

    """
    Answer user questions using document content.
    """

    prompt = f"""
You are an intelligent Document AI assistant.

Use ONLY the document information below.

DOCUMENT CONTENT:
{document_text[:15000]}

USER QUESTION:
{question}

Instructions:

1. Answer in simple English.
2. Use information from the document only.
3. Do not invent facts.
4. If the answer is unavailable, say:
   Information not found in the document.
5. Keep the answer clear and relevant.
"""

    try:

        response = ollama.chat(
            model=MODEL,
            messages=[
                {
                    "role": "user",
                    "content": prompt
                }
            ]
        )

        answer = response["message"]["content"]

        return answer

    except Exception as e:

        raise RuntimeError(
            f"AI chat failed: {e}"
        )
