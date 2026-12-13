
from modules.evaluation import (
    evaluate_extraction,
    evaluate_classification,
    evaluate_retrieval,
    evaluate_answer_similarity
)

# Example AI output
predicted = {
    "vendor_name": "ABC Technologies",
    "invoice_number": "INV-101",
    "total_amount": 15000,
    "tax_amount": 2700
}

# Correct answers verified from the original invoice
expected = {
    "vendor_name": "ABC Technologies",
    "invoice_number": "INV-101",
    "total_amount": 15000,
    "tax_amount": 2500
}

# 1. Field extraction evaluation
result = evaluate_extraction(predicted, expected)

print("\nFIELD EXTRACTION RESULTS")
print(result)

# 2. Classification evaluation
classification = evaluate_classification(
    "Invoice",
    "Invoice"
)

print("\nCLASSIFICATION CORRECT:", classification)

# 3. Retrieval evaluation
retrieved = ["chunk_1", "chunk_2", "chunk_3"]
relevant = ["chunk_1", "chunk_3", "chunk_4"]

recall = evaluate_retrieval(retrieved, relevant)

print("\nRETRIEVAL RECALL@3:", recall, "%")

# 4. Answer similarity
similarity = evaluate_answer_similarity(
    "The invoice total is 15000 rupees.",
    "The total invoice amount is 15000 rupees."
)

print("\nANSWER TEXT SIMILARITY:", similarity, "%")
