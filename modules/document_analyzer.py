
import ollama
import json


MODEL = "qwen2.5:3b"


def analyze_document(document_text):

    """
    Analyze document using Qwen LLM.
    Returns structured JSON.
    """

    prompt = f"""
You are an expert Document AI assistant.

Analyze the following document.

DOCUMENT:
{document_text[:15000]}

Extract these details:

1. Document type
2. Company or person name
3. Invoice number (if available)
4. Document date
5. Total amount (if available)
6. Tax amount (if available)
7. Important information

Return a valid JSON object with this structure:

{{
    "document_type": "",
    "name": "",
    "invoice_number": null,
    "document_date": null,
    "total_amount": null,
    "tax_amount": null,
    "important_information": []
}}

Rules:
- Do not invent information.
- Use null when information is unavailable.
- Return only valid JSON.
- Do not include Markdown.
"""

    try:

        response = ollama.chat(
            model=MODEL,
            messages=[
                {
                    "role": "user",
                    "content": prompt
                }
            ],
            format="json"
        )

        result = response["message"]["content"]

        # Convert JSON string into Python dictionary
        data = json.loads(result)

        return data

    except json.JSONDecodeError as e:

        raise ValueError(
            f"AI returned invalid JSON: {e}"
        )

    except Exception as e:

        raise RuntimeError(
            f"Document analysis failed: {e}"
        )
