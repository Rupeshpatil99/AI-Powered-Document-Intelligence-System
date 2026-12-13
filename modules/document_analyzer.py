
import ollama
import json

MODEL = "qwen2.5:3b"


def analyze_document(document_text):
    """
    Identify document type and extract relevant information
    using Qwen 2.5 3B.
    """

    if not document_text or not document_text.strip():
        raise ValueError("No document text available for analysis.")

    prompt = f"""
You are an expert Document Intelligence AI.

Analyze the document and identify its type.

DOCUMENT CONTENT:
{document_text[:15000]}

Identify whether the document is:
1. Invoice
2. Resume
3. Bank Statement
4. Other

Extract information according to the document type.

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

Return ONLY valid JSON using this structure:

{{
    "document_type": "",
    "name": null,
    "invoice_number": null,
    "document_date": null,
    "total_amount": null,
    "tax_amount": null,
    "extracted_data": {{}},
    "important_information": []
}}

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
        data = json.loads(result)

        # Validate the basic output structure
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
