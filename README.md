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
│
├── modules/
│   ├── __init__.py
│   ├── model_status.py
│   ├── rag_engine.py
│   ├── ai_chat.py
│   ├── document_analyzer.py
│   ├── evaluation.py
│   ├── ocr_engine.py
│   └── pdf_extractor.py
│
├── uploads/
└── outputs/
```

## ⚙️ Installation and Setup

### 1. Clone the Repository

```bash
git clone https://github.com/Rupeshpatil99/AI-Powered-Document-Intelligence-System.git
```

```bash
cd AI-Powered-Document-Intelligence-System
```

### 2. Create a Virtual Environment

```bash
python -m venv venv
```

Activate it in Windows PowerShell:

```powershell
.\venv\Scripts\Activate
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

### 4. Install Ollama

Download and install Ollama:

https://ollama.com/download

Pull the required AI models:

```bash
ollama pull qwen2.5:3b
```

```bash
ollama pull nomic-embed-text
```

Make sure Ollama is running before starting the application.

### 5. Install Tesseract OCR

Download Tesseract OCR for Windows:

https://github.com/UB-Mannheim/tesseract/wiki

Update the Tesseract executable path in `modules/ocr_engine.py` if your installation directory is different.

### 6. Run the Application

```bash
streamlit run app.py
```

The application will open in your browser.

## 🔄 How It Works

1. **Upload Document:** The user uploads a PDF or image.
2. **Text Extraction:** The system extracts text using PyMuPDF or Tesseract OCR.
3. **Document Analysis:** Qwen 2.5 analyzes and classifies the document.
4. **Information Extraction:** Important fields are extracted into structured JSON.
5. **Text Chunking:** Extracted text is divided into smaller sections.
6. **Embedding Generation:** Nomic Embed Text converts chunks into numerical vectors.
7. **Semantic Retrieval:** The system retrieves relevant sections based on the user's question.
8. **AI Chat:** Qwen generates an answer using the retrieved document context.
9. **Export:** Users can download the analysis results.

## 🧪 Evaluation

The project includes evaluation functions for:

- Field-level extraction accuracy
- Document classification accuracy
- Retrieval recall
- Answer text similarity

Run the evaluation script:

```bash
python test_evaluation.py
```

*Note: The included evaluation script uses sample test data. Real-world performance should be measured against manually verified documents and expected answers.*

## 🎯 Project Objective

The objective of this project is to demonstrate how Generative AI, OCR, and RAG can automate document processing and information retrieval.

It aims to reduce manual document reading, improve information accessibility, and provide an interactive way to understand unstructured documents.

## 🔮 Future Improvements

- Support for Word and Excel documents.
- Persistent vector database integration.
- Multi-document question answering.
- Improved OCR for complex layouts and tables.
- User authentication and document management.
- Document comparison and summarization.
- Deployment using Streamlit Cloud or another hosting platform.

## 👨‍💻 Author

**Rupesh Patil**

- GitHub: https://github.com/Rupeshpatil99
- LinkedIn: https://www.linkedin.com/in/rupesh-patil-6ab86a250

