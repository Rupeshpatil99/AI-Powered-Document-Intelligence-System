
import streamlit as st
import json
import pandas as pd

from modules.pdf_extractor import extract_text_from_pdf
from modules.ocr_engine import extract_text_from_image
from modules.document_analyzer import analyze_document
from modules.ai_chat import chat_with_document


# =========================================
# 1. PAGE CONFIGURATION
# =========================================

st.set_page_config(
    page_title="DocuMind AI",
    page_icon="📄",
    layout="wide",
    initial_sidebar_state="expanded"
)


# =========================================
# 2. CUSTOM CSS
# =========================================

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


# =========================================
# 3. SESSION STATE
# =========================================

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


# =========================================
# 4. SIDEBAR
# =========================================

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

    st.success("● Ollama Connected")

    st.caption("Model: Qwen 2.5 3B")

    st.caption("Processing: Local LLM")

    st.divider()

    if st.button("🗑️ Clear Current Document"):

        st.session_state.document_text = ""
        st.session_state.analysis_result = None
        st.session_state.file_id = None
        st.session_state.file_name = None
        st.session_state.chat_history = []

        st.rerun()


# =========================================
# 5. DOCUMENT UPLOAD FUNCTION
# =========================================

def process_document(uploaded_file):

    file_bytes = uploaded_file.getvalue()

    if uploaded_file.name.lower().endswith(".pdf"):

        text = extract_text_from_pdf(file_bytes)

    else:

        text = extract_text_from_image(file_bytes)

    return text


# =========================================
# 6. HEADER
# =========================================

st.markdown(
    '<div class="main-title">DocuMind AI</div>',
    unsafe_allow_html=True
)

st.markdown(
    '<div class="subtitle">Your intelligent AI-powered document assistant</div>',
    unsafe_allow_html=True
)

st.write("")


# =========================================
# 7. DASHBOARD
# =========================================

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

        st.info(
            f"Active document: {st.session_state.file_name}"
        )

    else:

        st.info("No document uploaded yet.")


# =========================================
# 8. UPLOAD DOCUMENT
# =========================================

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


# =========================================
# 9. OCR WORKSPACE
# =========================================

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


# =========================================
# 10. AI DOCUMENT ANALYSIS
# =========================================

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


# =========================================
# 11. CHAT WITH DOCUMENT
# =========================================

elif page == "💬 Chat with Document":

    st.subheader("Chat with Your Document 💬")

    text = st.session_state.document_text

    if text:

        st.caption(
            "Ask questions about your uploaded document."
        )

        # Display previous messages
        for message in st.session_state.chat_history:

            with st.chat_message(message["role"]):

                st.markdown(message["content"])

        # Chat input
        question = st.chat_input(
            "Ask something about your document..."
        )

        if question:

            st.session_state.chat_history.append(
                {
                    "role": "user",
                    "content": question
                }
            )

            with st.chat_message("user"):

                st.markdown(question)

            with st.chat_message("assistant"):

                with st.spinner("Qwen is thinking..."):

                    try:

                        answer = chat_with_document(
                            text,
                            question
                        )

                        st.markdown(answer)

                        st.session_state.chat_history.append(
                            {
                                "role": "assistant",
                                "content": answer
                            }
                        )

                    except Exception as e:

                        st.error(str(e))

    else:

        st.warning("Upload a document before starting a chat.")


# =========================================
# 12. EXPORT CENTER
# =========================================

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


# =========================================
# 13. FOOTER
# =========================================

st.divider()

st.caption(
    "DocuMind AI | Python | Streamlit | OCR | "
    "Ollama | Qwen 2.5 3B"
)
