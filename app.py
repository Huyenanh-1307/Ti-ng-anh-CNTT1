
import streamlit as st
from pypdf import PdfReader
from graph import build_graph
import time

# ==============================
# 1. PAGE CONFIG
# ==============================
st.set_page_config(
    page_title="AI Study Assistant",
    page_icon="📚",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ==============================
# 2. CUSTOM CSS
# ==============================
st.markdown("""
<style>
.stApp {
    background: #F5F7FC;
    color: #172554;
}

.block-container {
    padding-top: 2rem;
    padding-bottom: 3rem;
    max-width: 1250px;
}

[data-testid="stSidebar"] {
    background: #FFFFFF;
    border-right: 1px solid #E5E7EB;
}

.hero {
    background: linear-gradient(120deg, #172554, #4338CA);
    padding: 35px;
    border-radius: 22px;
    color: white;
    margin-bottom: 25px;
}

.hero h1 {
    color: white;
    font-size: 35px;
    margin-bottom: 10px;
}

.hero p {
    color: #DBEAFE;
    font-size: 16px;
}

.section-title {
    font-size: 23px;
    font-weight: 700;
    color: #172554;
    margin-top: 20px;
    margin-bottom: 12px;
}

.info-card {
    background: white;
    padding: 22px;
    border-radius: 16px;
    border: 1px solid #E5E7EB;
    margin-bottom: 15px;
}

.info-card h3 {
    color: #3730A3;
    font-size: 18px;
}

div.stButton > button {
    background: linear-gradient(90deg, #4338CA, #6366F1);
    color: white;
    border: none;
    border-radius: 12px;
    height: 50px;
    font-weight: 600;
    width: 100%;
}

div.stButton > button:hover {
    background: #3730A3;
    color: white;
}

div[data-testid="stFileUploader"] {
    background: white;
    border: 1px dashed #818CF8;
    border-radius: 16px;
    padding: 15px;
}

.stTabs [data-baseweb="tab-list"] {
    gap: 15px;
}

.stTabs [data-baseweb="tab"] {
    height: 50px;
    font-weight: 600;
}

footer {
    visibility: hidden;
}
</style>
""", unsafe_allow_html=True)

# ==============================
# 3. SIDEBAR
# ==============================
with st.sidebar:

    st.markdown("""
    <div style="padding:10px 0 25px 0">
        <h2 style="color:#4338CA">📚 Study AI</h2>
        <p style="color:#64748B">
            Intelligent Learning Assistant
        </p>
    </div>
    """, unsafe_allow_html=True)

    st.markdown("### Navigation")

    page = st.radio(
        "Menu",
        ["🏠 Home", "📖 Summarize Document", "ℹ️ About"],
        label_visibility="collapsed"
    )

    st.divider()

    st.markdown("### AI Assistant")

    st.success("Gemini AI")

    st.caption(
        "Powered by LangGraph workflow"
    )

    st.divider()

    st.caption("AI Study Assistant · 2026")


# ==============================
# 4. HOME PAGE
# ==============================
if page == "🏠 Home" or page == "📖 Summarize Document":

    st.markdown("""
    <div class="hero">
        <h1>AI Study Assistant</h1>
        <p>
            Transform your learning materials into
            clear, structured and intelligent summaries.
        </p>
        <p>
            Upload your PDF and let AI help you study smarter.
        </p>
    </div>
    """, unsafe_allow_html=True)

    st.markdown(
        '<div class="section-title">📄 Document Workspace</div>',
        unsafe_allow_html=True
    )

    col1, col2 = st.columns([1.5, 1])

    with col1:

        uploaded_file = st.file_uploader(
            "Upload your study document",
            type=["pdf"],
            help="Choose a text-based PDF document."
        )

        if uploaded_file:

            st.info(
                f"📎 Selected file: {uploaded_file.name}"
            )

    with col2:

        st.markdown("""
        <div class="info-card">
            <h3>✨ AI Features</h3>
            <p>• Intelligent document analysis</p>
            <p>• Automatic text summarization</p>
            <p>• Key information extraction</p>
            <p>• Summary quality evaluation</p>
        </div>
        """, unsafe_allow_html=True)

    st.markdown(
        '<div class="section-title">⚙️ Summary Settings</div>',
        unsafe_allow_html=True
    )

    col3, col4 = st.columns(2)

    with col3:

        summary_style = st.selectbox(
            "Summary Style",
            [
                "Concise",
                "Detailed",
                "Chapter-oriented"
            ]
        )

    with col4:

        language = st.selectbox(
            "Output Language",
            [
                "English",
                "Vietnamese"
            ]
        )

    user_request = st.text_area(
        "Additional Instructions",
        placeholder=(
            "Example: Focus on important concepts "
            "and prepare a summary for exam revision."
        ),
        height=100
    )

    st.markdown("")

    if st.button(
        "✨ Generate Intelligent Summary",
        use_container_width=True
    ):

        if uploaded_file is None:

            st.warning(
                "Please upload a PDF document first."
            )

        else:

            try:

                with st.spinner(
                    "Reading and extracting PDF content..."
                ):

                    reader = PdfReader(uploaded_file)

                    document_text = ""

                    for pdf_page in reader.pages:

                        document_text += (
                            pdf_page.extract_text() or ""
                        ) + "\n"

                if not document_text.strip():

                    st.error(
                        "No readable text found in this PDF. "
                        "Please upload a text-based PDF."
                    )

                else:

                    if language == "Vietnamese":

                        user_request += (
                            "\nPlease write the summary "
                            "and analysis in Vietnamese."
                        )

                    initial_state = {
                        "document_text": document_text[:20000],
                        "user_request": user_request,
                        "summary_style": summary_style,
                        "analysis": "",
                        "summary": "",
                        "feedback": "",
                        "attempts": 0,
                        "approved": False
                    }

                    progress = st.progress(0)

                    with st.spinner(
                        "AI is analyzing and summarizing your document..."
                    ):

                        progress.progress(25)

                        agent = build_graph()

                        result = agent.invoke(
                            initial_state
                        )

                        progress.progress(100)

                    st.success(
                        "Your document has been processed successfully!"
                    )

                    # ==============================
                    # RESULT METRICS
                    # ==============================

                    st.markdown(
                        '<div class="section-title">'
                        '📊 Processing Overview</div>',
                        unsafe_allow_html=True
                    )

                    m1, m2, m3 = st.columns(3)

                    with m1:
                        st.metric(
                            "Total Pages",
                            len(reader.pages)
                        )

                    with m2:
                        st.metric(
                            "Characters Extracted",
                            f"{len(document_text):,}"
                        )

                    with m3:
                        st.metric(
                            "AI Attempts",
                            result["attempts"]
                        )

                    st.divider()

                    # ==============================
                    # RESULT TABS
                    # ==============================

                    tab1, tab2, tab3 = st.tabs(
                        [
                            "📝 Summary",
                            "🔍 Document Analysis",
                            "✅ Quality Evaluation"
                        ]
                    )

                    with tab1:

                        st.markdown(
                            '<div class="section-title">'
                            'Generated Summary</div>',
                            unsafe_allow_html=True
                        )

                        st.markdown(
                            '<div class="info-card">',
                            unsafe_allow_html=True
                        )

                        st.markdown(
                            result["summary"]
                        )

                        st.markdown(
                            '</div>',
                            unsafe_allow_html=True
                        )

                        st.download_button(
                            "⬇️ Download Summary",
                            data=result["summary"],
                            file_name="study_summary.txt",
                            mime="text/plain"
                        )

                    with tab2:

                        st.markdown(
                            '<div class="section-title">'
                            'Document Insights</div>',
                            unsafe_allow_html=True
                        )

                        st.markdown(
                            result["analysis"]
                        )

                    with tab3:

                        st.markdown(
                            '<div class="section-title">'
                            'AI Quality Review</div>',
                            unsafe_allow_html=True
                        )

                        st.markdown(
                            result["feedback"]
                        )

                        if result["approved"]:

                            st.success(
                                "Summary passed the AI review."
                            )

                        else:

                            st.warning(
                                "The summary did not receive "
                                "a PASS result from the AI evaluator."
                            )

            except Exception as e:

                st.error(
                    f"An error occurred: {str(e)}"
                )


# ==============================
# 5. ABOUT PAGE
# ==============================
elif page == "ℹ️ About":

    st.markdown("""
    <div class="hero">
        <h1>About AI Study Assistant</h1>
        <p>
            An intelligent study document summarization
            agent built with LangGraph and Gemini AI.
        </p>
    </div>
    """, unsafe_allow_html=True)

    st.markdown("""
    ### Project Overview

    This application helps students process and
    summarize learning materials automatically.

    ### Technologies

    - Python
    - LangGraph
    - Gemini AI
    - Streamlit
    - PyPDF

    ### Workflow

    1. Upload PDF
    2. Extract document text
    3. Analyze document
    4. Generate summary
    5. Evaluate summary
    6. Display results
    """)
