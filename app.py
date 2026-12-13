
import streamlit as st
import json
import pandas as pd

from modules.pdf_extractor import extract_text_from_pdf
from modules.ocr_engine import extract_text_from_image
from modules.document_analyzer import analyze_document
from modules.ai_chat import chat_with_document
from modules.model_status import check_ollama

from modules.rag_engine import (
    split_into_chunks,
    create_embeddings,
    retrieve_relevant_context
)

st.set_page_config(
    page_title="DocuMind AI",
    page_icon="📄",
    layout="wide",
    initial_sidebar_state="expanded"
)

st.markdown("""
<style>

.stApp {
    background-color: #0b1120;
    color: #f1f5f9;
}

[data-testid="stSidebar"] {
    background-color: #111827;
    border-right: 1px solid #263449;
}

.main-title {
    font-size: 34px;
    font-weight: 800;
    color: #ffffff;
}

.subtitle {
    color: #94a3b8;
    font-size: 15px;
}

div[data-testid="stMetric"] {
    background-color: #172338;
    border: 1px solid #293b55;
    padding: 18px;
    border-radius: 12px;
}

.stButton > button {
    background: linear-gradient(90deg, #6366f1, #8b5cf6);
    color: white;
    border: none;
    border-radius: 9px;
    padding: 10px 20px;
    font-weight: 600;
    width: 100%;
}

.stButton > button:hover {
    border: 1px solid #a78bfa;
    color: white;
}

div[data-testid="stFileUploader"] {
    background-color: #172338;
    padding: 15px;
    border-radius: 12px;
}

</style>
""", unsafe_allow_html=True)

defaults = {
    "document_text": "",
    "analysis_result": None,
    "file_id": None,
    "file_name": None,
    "chat_history": [],
    "total_processed": 0
}

for key, value in defaults.items():

    if key not in st.session_state:
        st.session_state[key] = value

with st.sidebar:

    st.markdown("# 📄 DocuMind AI")

    st.caption("Intelligent Document Processing")

    st.divider()

    page = st.radio(
        "NAVIGATION",
        [
            "🏠 Dashboard",
            "📤 Upload Document",
            "🔍 OCR Workspace",
            "🤖 AI Analysis",
            "💬 Chat with Document",
            "📥 Export Results"
        ]
    )

    st.divider()

    st.markdown("### AI Configuration")

    status = check_ollama()

if status["connected"] and status["model_available"]:
    st.success("Ollama Connected")
    st.caption("Qwen 2.5 3B Ready")

elif status["connected"]:
    st.warning("Ollama Running")
    st.caption("Qwen model not installed")

else:
    st.error("Ollama Disconnected")
    st.caption(status["message"])

    st.caption("Model: Qwen 2.5 3B")

    st.caption("Processing: Local LLM")

    st.divider()

    if st.button("🗑️ Clear Current Document"):

        st.session_state.document_text = ""
        st.session_state.analysis_result = None
        st.session_state.file_id = None
        st.session_state.file_name = None
        st.session_state.chat_history = []
        st.session_state.pop("rag_chunks", None)
        st.session_state.pop("rag_embeddings", None)
        st.session_state.pop("rag_file_id", None)

        st.rerun()

def process_document(uploaded_file):

    file_bytes = uploaded_file.getvalue()

    if uploaded_file.name.lower().endswith(".pdf"):

        text = extract_text_from_pdf(file_bytes)

    else:

        text = extract_text_from_image(file_bytes)

    return text

st.markdown(
    '<div class="main-title">DocuMind AI</div>',
    unsafe_allow_html=True
)

st.markdown(
    '<div class="subtitle">Your intelligent AI-powered document assistant</div>',
    unsafe_allow_html=True
)

st.write("")

if page == "🏠 Dashboard":

    st.subheader("Welcome to your AI Workspace 👋")

    st.write(
        "Upload, extract, analyze and chat with your documents."
    )

    col1, col2, col3, col4 = st.columns(4)

    col1.metric(
        "Documents Processed",
        st.session_state.total_processed
    )

    col2.metric(
        "Extracted Characters",
        len(st.session_state.document_text)
    )

    col3.metric(
        "Extracted Words",
        len(st.session_state.document_text.split())
    )

    col4.metric(
        "AI Analysis",
        "Completed" if st.session_state.analysis_result else "Pending"
    )

    st.divider()

    st.subheader("Quick Actions")

    c1, c2, c3 = st.columns(3)

    with c1:

        st.markdown("### 📤 Upload")

        st.write("Upload your PDF or image document.")

        if st.button("Open Upload Workspace"):

            st.session_state.navigation = "📤 Upload Document"
            st.rerun()

    with c2:

        st.markdown("### 🤖 Analyze")

        st.write("Extract meaningful information using AI.")

        if st.button("Open AI Analysis"):

            st.session_state.navigation = "🤖 AI Analysis"
            st.rerun()

    with c3:

        st.markdown("### 💬 Chat")

        st.write("Ask questions about your documents.")

        if st.button("Open AI Chat"):

            st.session_state.navigation = "💬 Chat with Document"
            st.rerun()

    st.divider()

    st.subheader("Current Document")

    if st.session_state.file_name:

        st.info(f"Active document: {st.session_state.file_name}")

    else:

        st.info("No document uploaded yet.")

elif page == "📤 Upload Document":

    st.subheader("Upload Your Document")

    st.write(
        "Supported formats: PDF, JPG, JPEG and PNG"
    )

    uploaded_file = st.file_uploader(
        "Choose your document",
        type=["pdf", "jpg", "jpeg", "png"]
    )

    if uploaded_file:

        current_id = (
            uploaded_file.name,
            uploaded_file.size
        )

        if current_id != st.session_state.file_id:

            st.session_state.document_text = ""
            st.session_state.analysis_result = None
            st.session_state.chat_history = []
            st.session_state.pop("rag_chunks", None)
            st.session_state.pop("rag_embeddings", None)
            st.session_state.pop("rag_file_id", None)
            st.session_state.file_id = current_id
            st.session_state.file_name = uploaded_file.name

        st.success(
            f"Selected: {uploaded_file.name}"
        )

        col1, col2 = st.columns(2)

        with col1:

            st.metric(
                "File Size",
                f"{uploaded_file.size / 1024:.2f} KB"
            )

        with col2:

            st.metric(
                "File Type",
                uploaded_file.type or "Unknown"
            )

        # Image preview
        if uploaded_file.name.lower().endswith(
            (".jpg", ".jpeg", ".png")
        ):

            st.image(
                uploaded_file,
                caption="Uploaded Document",
                use_container_width=True
            )

        # PDF preview
        elif uploaded_file.name.lower().endswith(".pdf"):

            st.info("PDF document selected.")

        if st.button("🚀 Extract Document Text"):

            with st.spinner("Processing document..."):

                try:

                    text = process_document(uploaded_file)

                    st.session_state.document_text = text

                    st.session_state.total_processed += 1

                    st.success("Document processed successfully!")

                    st.rerun()

                except Exception as e:

                    st.error(str(e))

elif page == "🔍 OCR Workspace":

    st.subheader("OCR Extraction Workspace")

    text = st.session_state.document_text

    if text:

        col1, col2, col3 = st.columns(3)

        col1.metric(
            "Characters",
            len(text)
        )

        col2.metric(
            "Words",
            len(text.split())
        )

        col3.metric(
            "Lines",
            len(text.splitlines())
        )

        st.divider()

        st.subheader("Extracted Text")

        st.text_area(
            "OCR Output",
            value=text,
            height=350
        )

        st.download_button(
            "⬇️ Download Extracted Text",
            data=text,
            file_name="extracted_document.txt",
            mime="text/plain"
        )

    else:

        st.warning("Please upload and extract a document first.")

elif page == "🤖 AI Analysis":

    st.subheader("AI Document Intelligence")

    text = st.session_state.document_text

    if text:

        st.write(
            "Let Qwen understand your document and extract important information."
        )

        if st.button("🧠 Analyze Document"):

            with st.spinner("Qwen is analyzing your document..."):

                try:

                    result = analyze_document(text)

                    st.session_state.analysis_result = result

                    st.success("Analysis completed!")

                except Exception as e:

                    st.error(str(e))

        result = st.session_state.analysis_result

        if result:

            st.divider()

            st.subheader("Extracted Information")

            st.json(result)

            st.download_button(
                "⬇️ Download JSON",
                data=json.dumps(result, indent=4),
                file_name="analysis_result.json",
                mime="application/json"
            )

            # Display information as table
            st.subheader("Information Table")

            result_df = pd.DataFrame(
                list(result.items()),
                columns=["Field", "Extracted Value"]
            )

            st.dataframe(
                result_df,
                use_container_width=True
            )

    else:

        st.warning("Upload a document first.")


elif page == "🤖 AI Analysis":

    st.title("🤖 AI Document Analysis")
    st.write("Intelligent document insights powered by Qwen 2.5 3B.")

    if not st.session_state.document_text:
        st.warning("Please upload and extract a document first.")

    else:

        if st.button("🚀 Analyze Document", type="primary"):

            with st.spinner("AI is analyzing your document..."):
                try:
                    result = analyze_document(
                        st.session_state.document_text
                    )

                    st.session_state.analysis_result = result

                    st.success("Document analysis completed!")

                except Exception as e:
                    st.error(f"Analysis failed: {e}")

        result = st.session_state.analysis_result

        if result:

            document_type = str(
                result.get("document_type", "Other")
            ).strip().lower()

            st.divider()

            st.subheader(
                f"📄 Document Type: {result.get('document_type', 'Unknown')}"
            )

            # COMMON INFORMATION
            st.subheader("📌 Extracted Information")

            col1, col2, col3 = st.columns(3)

            col1.metric(
                "Name",
                str(result.get("name") or "Not found")
            )

            col2.metric(
                "Document Date",
                str(result.get("document_date") or "Not found")
            )

            col3.metric(
                "Total Amount",
                str(result.get("total_amount") or "Not found")
            )

            details = result.get("extracted_data", {})

            # INVOICE DASHBOARD
            if "invoice" in document_type:

                st.divider()
                st.subheader("🧾 Invoice Details")

                c1, c2, c3 = st.columns(3)

                c1.metric(
                    "Invoice Number",
                    str(result.get("invoice_number") or "N/A")
                )

                c2.metric(
                    "Tax Amount",
                    str(result.get("tax_amount") or "N/A")
                )

                c3.metric(
                    "Total Amount",
                    str(result.get("total_amount") or "N/A")
                )

                st.write("**Additional Invoice Information**")
                st.json(details)

            # RESUME DASHBOARD
            elif "resume" in document_type:

                st.divider()
                st.subheader("👨‍💻 Resume Analysis")

                st.write("### Contact Information")

                st.write(
                    "**Email:**",
                    details.get("email", "Not found")
                )

                st.write(
                    "**Phone:**",
                    details.get("phone", "Not found")
                )

                st.write(
                    "**Location:**",
                    details.get("location", "Not found")
                )

                st.write("### Skills")

                skills = details.get("skills", [])

                if isinstance(skills, list) and skills:
                    st.write(", ".join(map(str, skills)))
                else:
                    st.info("No skills found.")

                st.write("### Education")
                st.json(details.get("education", []))

                st.write("### Work Experience")
                st.json(details.get("work_experience", []))

                st.write("### Certifications")
                st.json(details.get("certifications", []))

                st.write("### Projects")
                st.json(details.get("projects", []))

            # BANK STATEMENT DASHBOARD
            elif "bank" in document_type:

                st.divider()
                st.subheader("🏦 Bank Statement Analysis")

                c1, c2 = st.columns(2)

                c1.metric(
                    "Opening Balance",
                    str(details.get("opening_balance", "N/A"))
                )

                c2.metric(
                    "Closing Balance",
                    str(details.get("closing_balance", "N/A"))
                )

                st.write(
                    "**Account Holder:**",
                    details.get("account_holder_name", "Not found")
                )

                st.write(
                    "**Bank:**",
                    details.get("bank_name", "Not found")
                )

                transactions = details.get("transactions", [])

                if isinstance(transactions, list) and transactions:

                    st.subheader("Transaction History")

                    df = pd.DataFrame(transactions)

                    st.dataframe(
                        df,
                        use_container_width=True,
                        hide_index=True
                    )

                    csv_data = df.to_csv(index=False).encode("utf-8")

                    st.download_button(
                        "⬇️ Download Transactions CSV",
                        data=csv_data,
                        file_name="bank_transactions.csv",
                        mime="text/csv"
                    )

                else:
                    st.info("No transactions found.")

            # OTHER DOCUMENTS
            else:

                st.divider()
                st.subheader("📑 Other Document Information")
                st.json(details)

            # IMPORTANT INFORMATION
            st.divider()
            st.subheader("⭐ Important Information")

            important = result.get(
                "important_information", []
            )

            if important:
                for item in important:
                    st.write(f"• {item}")
            else:
                st.info("No additional information found.")

            # COMPLETE JSON
            st.divider()
            with st.expander("View Complete JSON Output"):
                st.json(result)

            json_data = json.dumps(
                result,
                indent=4,
                ensure_ascii=False
            )

            st.download_button(
                "⬇️ Download Complete JSON",
                data=json_data,
                file_name="document_analysis.json",
                mime="application/json"
            )

elif page == "💬 Chat with Document":

    st.subheader("Chat with your document")

    if not st.session_state.document_text:

        st.warning("Upload and extract a document before chatting.")

    else:

        for message in st.session_state.chat_history:
            with st.chat_message(message["role"]):
                st.markdown(message["content"])

        prompt = st.chat_input("Ask a question about your document...")

        if prompt:

            try:

                # Build the document index only once per uploaded document.
                if (
                    "rag_chunks" not in st.session_state
                    or st.session_state.get("rag_file_id")
                    != st.session_state.file_id
                ):

                    with st.spinner("Creating document embeddings..."):

                        chunks = split_into_chunks(
                            st.session_state.document_text
                        )

                        embeddings = create_embeddings(chunks)

                        st.session_state.rag_chunks = chunks
                        st.session_state.rag_embeddings = embeddings
                        st.session_state.rag_file_id = st.session_state.file_id

                with st.spinner("Searching relevant document information..."):

                    context = retrieve_relevant_context(
                        prompt,
                        st.session_state.rag_chunks,
                        st.session_state.rag_embeddings,
                        top_k=4
                    )

                answer = chat_with_document(
                    st.session_state.document_text,
                    prompt,
                    st.session_state.chat_history,
                    context
                )

                st.session_state.chat_history.extend([
                    {"role": "user", "content": prompt},
                    {"role": "assistant", "content": answer}
                ])

                with st.chat_message("user"):
                    st.markdown(prompt)

                with st.chat_message("assistant"):
                    st.markdown(answer)

            except Exception as e:
                st.error(f"Unable to answer your question: {e}")

elif page == "📥 Export Results":

    st.subheader("Export Center")

    text = st.session_state.document_text

    result = st.session_state.analysis_result

    if text:

        st.success("Your document data is ready.")

        st.download_button(
            "📄 Download Extracted Text",
            data=text,
            file_name="document_text.txt",
            mime="text/plain"
        )

        if result:

            st.download_button(
                "📊 Download Analysis JSON",
                data=json.dumps(result, indent=4),
                file_name="document_analysis.json",
                mime="application/json"
            )

            export_df = pd.DataFrame(
                list(result.items()),
                columns=["Field", "Value"]
            )

            st.download_button(
                "📥 Download Analysis CSV",
                data=export_df.to_csv(index=False),
                file_name="document_analysis.csv",
                mime="text/csv"
            )

        else:

            st.info(
                "Run AI Analysis to unlock JSON and CSV exports."
            )

    else:

        st.warning("No document available for export.")

st.divider()

st.caption(
    "DocuMind AI | Python | Streamlit | OCR | "
    "Ollama | Qwen 2.5 3B"
)
