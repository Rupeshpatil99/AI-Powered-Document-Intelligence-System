# AI-Powered Document Intelligence System

An AI-powered application that extracts, analyzes, classifies, and understands documents using Generative AI, OCR, and Retrieval-Augmented Generation (RAG).

The system allows users to upload PDF and image documents, automatically extract their content, generate structured information, and ask questions through an AI-powered chat interface.

## 🚀 Features

- **Document Upload:** Upload PDF, JPG, and PNG files.
- **Text Extraction:** Extract text from PDFs using PyMuPDF.
- **OCR Processing:** Extract text from scanned documents and images using Tesseract OCR.
- **AI Document Classification:** Automatically classify documents into:
  - Invoice
  - Resume
  - Bank Statement
  - Other
- **Information Extraction:** Extract important fields and structured information from documents using Qwen 2.5.
- **AI Document Chat:** Ask questions and receive answers based on uploaded documents.
- **RAG Integration:** Retrieve relevant document sections using embeddings and semantic similarity.
- **Chat History:** Maintain conversation history during the session.
- **Export Results:** Download extracted information in JSON, CSV, and TXT formats.
- **Evaluation:** Evaluate extraction accuracy, classification, retrieval, and answer similarity.

## 🛠️ Technologies Used

| Technology | Purpose |
|---|---|
| Python | Core programming |
| Streamlit | Interactive web application |
| Ollama | Run local AI models |
| Qwen 2.5:3b | Document analysis and AI responses |
| Nomic Embed Text | Generate text embeddings |
| PyMuPDF | PDF text extraction |
| Tesseract OCR | Image and scanned PDF text extraction |
| Pandas | Data processing |
| NumPy | Similarity calculations |
| Scikit-learn concepts | Semantic retrieval using cosine similarity |

## 📁 Project Structure

```text
AI_Document_Intelligence/
│
├── app.py
├── requirements.txt
├── README.md
├── .gitignore
├── test_evaluation.py
