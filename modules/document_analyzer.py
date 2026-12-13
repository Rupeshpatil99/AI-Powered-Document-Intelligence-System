
import os
import json
import ollama
import streamlit as st
from google import genai


LOCAL_MODEL = "qwen2.5:3b"
GEMINI_MODEL = "gemini-3.5-flash-lite"


def get_setting(key, default=None):
    try:
        return st.secrets.get(key, os.getenv(key, default))
    except Exception:
        return os.getenv(key, default)


def analyze_document(document_text):
    """
    Classify documents and extract structured information
    using local Ollama or cloud Gemini.
    """

    if not document_text or not document_text.strip():
        raise ValueError("No document text available for analysis.")

    provider = get_setting("AI_PROVIDER", "ollama").lower()

    prompt = f"""
You are an expert Document Intelligence AI.

Analyze the following document and identify its type.

DOCUMENT CONTENT:
{document_text[:15000]}

Identify whether the document is:
1. Invoice
2. Resume
3. Bank Statement
4. Other

For an INVOICE, extract:
- Vendor name
- Customer name
- Invoice number
- Invoice date
- Due date
- Subtotal
- Tax amount
- Total amount
- Currency

For a RESUME, extract:
- Full name
- Email
- Phone
- Location
- Skills
- Education
- Work experience
- Certifications
- Projects

For a BANK STATEMENT, extract:
- Account holder name
- Bank name
- Account number (mask all but last four digits)
- Statement period
- Opening balance
- Closing balance
- Transactions (date, description, debit, credit, balance)

For OTHER documents, extract:
- Main subject
- People or organizations mentioned
- Important dates
- Important information

Return a JSON object with these keys:
- document_type
- name
- invoice_number
- document_date
- total_amount
- tax_amount
- extracted_data
- important_information

Rules:
- Never invent information.
- Use null when a value is unavailable.
- Use empty arrays when lists are unavailable.
- Keep transaction values accurate.
- Do not expose complete bank account numbers.
- Preserve the original meaning of the document.
- Return valid JSON only.
"""

    try:
        if provider == "ollama":

            response = ollama.chat(
                model=LOCAL_MODEL,
                messages=[
                    {"role": "user", "content": prompt}
                ],
                format="json"
            )

            result = response["message"]["content"]

        elif provider == "gemini":

            api_key = get_setting("GEMINI_API_KEY")

            if not api_key:
                raise ValueError(
                    "GEMINI_API_KEY is missing from Streamlit Secrets."
                )

            client = genai.Client(api_key=api_key)

            response = client.models.generate_content(
                model=get_setting("GEMINI_MODEL", GEMINI_MODEL),
                contents=prompt,
                config={
                    "response_mime_type": "application/json"
                }
            )

            result = response.text

            if not result:
                raise ValueError("Gemini returned an empty response.")

        else:
            raise ValueError(
                f"Unsupported AI provider: {provider}"
            )

        data = json.loads(result)

        if not isinstance(data, dict):
            raise ValueError("AI response must be a JSON object.")

        required_keys = [
            "document_type",
            "name",
            "invoice_number",
            "document_date",
            "total_amount",
            "tax_amount",
            "extracted_data",
            "important_information"
        ]

        for key in required_keys:
            if key not in data:
                data[key] = None

        if not isinstance(data["extracted_data"], dict):
            data["extracted_data"] = {}

        if not isinstance(data["important_information"], list):
            data["important_information"] = []

        return data

    except json.JSONDecodeError as e:
        raise ValueError(f"AI returned invalid JSON: {e}")

    except Exception as e:
        raise RuntimeError(f"Document analysis failed: {e}")
