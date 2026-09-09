import streamlit as st
from pathlib import Path

from config import validate_config
from generation import generate_answer
from index_documents import index_document
from retrieval import retrieve_documents


# =========================================================
# Configuration
# =========================================================

UPLOAD_DIRECTORY = Path("data/uploads")

MAX_FILE_SIZE_MB = 10
MAX_FILE_SIZE_BYTES = MAX_FILE_SIZE_MB * 1024 * 1024


# =========================================================
# Helper Functions
# =========================================================

def get_safe_filename(filename: str) -> str:
    """Return a safe filename without directory components."""
    return Path(filename).name


# =========================================================
# Page Configuration
# =========================================================

st.set_page_config(
    page_title="Enterprise Knowledge Assistant",
    page_icon="📚",
    layout="wide",
)


# =========================================================
# Custom CSS
# =========================================================

st.markdown(
    """
    <style>

    /* ==============================
       Application Background
       ============================== */

    .stApp {
        background-color: #111318;
    }

    .block-container {
        max-width: 1180px;
        padding-top: 2.2rem;
        padding-bottom: 2rem;
    }


    /* ==============================
       Header
       ============================== */

    .app-header {
        padding-bottom: 1.5rem;
    }

    .app-title {
        font-size: 2.1rem;
        font-weight: 700;
        letter-spacing: -0.5px;
    }

    .app-description {
        color: #9ca3af;
        font-size: 0.95rem;
        margin-top: 0.25rem;
    }


    /* ==============================
       Statistics
       ============================== */

    [data-testid="stMetric"] {
        background-color: #191c23;
        border: 1px solid #292d36;
        padding: 0.8rem 1rem;
        border-radius: 10px;
    }

    [data-testid="stMetricLabel"] {
        color: #9ca3af !important;
    }


    /* ==============================
       Containers
       ============================== */

    [data-testid="stVerticalBlockBorderWrapper"] {
        background-color: #171a20;
        border-color: #292d36;
        border-radius: 12px;
    }


    /* ==============================
       Input
       ============================== */

    [data-testid="stTextInput"] input {
        background-color: #1c2028;
        border: 1px solid #343945;
        border-radius: 8px;
    }

    [data-testid="stTextInput"] input:focus {
        border-color: #6366f1;
        box-shadow: 0 0 0 1px #6366f1;
    }


    /* ==============================
       Buttons
       ============================== */

    .stButton > button {
        border-radius: 8px;
        min-height: 2.5rem;
        font-weight: 600;
    }


    /* ==============================
       File Uploader
       ============================== */

    [data-testid="stFileUploader"] {
        background-color: #1c2028;
        border-radius: 8px;
    }


    /* ==============================
       Expander
       ============================== */

    [data-testid="stExpander"] {
        background-color: #191c23;
        border: 1px solid #292d36;
        border-radius: 8px;
    }


    /* ==============================
       Chat Messages
       ============================== */

    [data-testid="stChatMessage"] {
        background-color: #191c23;
        border: 1px solid #292d36;
        border-radius: 10px;
        padding: 0.8rem 1rem;
    }


    /* ==============================
       Footer
       ============================== */

    .footer {
        text-align: center;
        color: #6b7280;
        font-size: 0.75rem;
        padding-top: 2rem;
    }

    </style>
    """,
    unsafe_allow_html=True,
)


# =========================================================
# Validate Configuration
# =========================================================

try:
    validate_config()

except ValueError as error:
    st.error(f"Configuration error: {error}")
    st.stop()


# =========================================================
# Session State
# =========================================================

if "indexed_documents" not in st.session_state:
    st.session_state.indexed_documents = []

if "indexed_chunks" not in st.session_state:
    st.session_state.indexed_chunks = 0

if "last_answer" not in st.session_state:
    st.session_state.last_answer = None

if "last_sources" not in st.session_state:
    st.session_state.last_sources = []

if "selected_question" not in st.session_state:
    st.session_state.selected_question = ""


# =========================================================
# Header
# =========================================================

st.markdown(
    """
    <div class="app-header">
        <div class="app-title">
            📚 Enterprise Knowledge Assistant
        </div>
        <div class="app-description">
            Search your enterprise documents and get grounded answers
            using Retrieval-Augmented Generation.
        </div>
    </div>
    """,
    unsafe_allow_html=True,
)


# =========================================================
# Statistics
# =========================================================

documents_count = len(
    st.session_state.indexed_documents
)

chunks_count = st.session_state.indexed_chunks


metric1, metric2, metric3 = st.columns(3)

with metric1:
    st.metric(
        "📄 Documents",
        documents_count,
    )

with metric2:
    st.metric(
        "🧩 Chunks",
        chunks_count,
    )

with metric3:
    st.metric(
        "⚡ Retrieval",
        "Pinecone",
    )


st.write("")


# =========================================================
# Main Workspace
# =========================================================

knowledge_column, assistant_column = st.columns(
    [0.85, 1.55],
    gap="large",
)


# =========================================================
# KNOWLEDGE BASE
# =========================================================

with knowledge_column:

    with st.container(border=True):

        st.subheader("📁 Knowledge Base")

        st.caption(
            "Upload documents to add them to the RAG knowledge base."
        )

        uploaded_file = st.file_uploader(
            "Upload PDF or TXT",
            type=["pdf", "txt"],
        )

        if uploaded_file is not None:

            file_size_mb = (
                uploaded_file.size / (1024 * 1024)
            )

            st.caption(
                f"📄 {uploaded_file.name} · "
                f"{file_size_mb:.2f} MB"
            )

            if st.button(
                "⚡ Index Document",
                use_container_width=True,
                type="primary",
            ):

                try:

                    if uploaded_file.size == 0:
                        raise ValueError(
                            "The uploaded file is empty."
                        )

                    if uploaded_file.size > MAX_FILE_SIZE_BYTES:
                        raise ValueError(
                            f"File is too large. "
                            f"Maximum size is "
                            f"{MAX_FILE_SIZE_MB} MB."
                        )

                    extension = Path(
                        uploaded_file.name
                    ).suffix.lower()

                    if extension not in {".pdf", ".txt"}:
                        raise ValueError(
                            "Unsupported file type."
                        )

                    UPLOAD_DIRECTORY.mkdir(
                        parents=True,
                        exist_ok=True,
                    )

                    safe_filename = get_safe_filename(
                        uploaded_file.name
                    )

                    upload_path = (
                        UPLOAD_DIRECTORY / safe_filename
                    )

                    with open(
                        upload_path,
                        "wb",
                    ) as file:

                        file.write(
                            uploaded_file.getbuffer()
                        )

                    with st.spinner(
                        "Processing and indexing..."
                    ):

                        chunk_count = index_document(
                            upload_path
                        )

                    if safe_filename not in (
                        st.session_state.indexed_documents
                    ):

                        st.session_state.indexed_documents.append(
                            safe_filename
                        )

                    st.session_state.indexed_chunks += (
                        chunk_count
                    )

                    st.success(
                        f"Indexed successfully · "
                        f"{chunk_count} chunks"
                    )

                except Exception as error:

                    st.error(
                        f"Indexing failed: {error}"
                    )


    # -----------------------------------------------------
    # Documents
    # -----------------------------------------------------

    with st.container(border=True):

        st.subheader("📄 Your Documents")

        if st.session_state.indexed_documents:

            for document in (
                st.session_state.indexed_documents
            ):

                st.write(
                    f"✓  {document}"
                )

        else:

            st.caption(
                "No documents indexed during this session."
            )


    # -----------------------------------------------------
    # Example Questions
    # -----------------------------------------------------

    with st.container(border=True):

        st.subheader("💡 Try asking")

        example_questions = [
            "How many annual leave days do employees get?",
            "How far in advance should leave be requested?",
            "Who approves leave requests?",
        ]

        for index, question in enumerate(
            example_questions
        ):

            if st.button(
                question,
                key=f"example_{index}",
                use_container_width=True,
            ):

                st.session_state.selected_question = (
                    question
                )


# =========================================================
# ASSISTANT
# =========================================================

with assistant_column:

    with st.container(border=True):

        st.subheader("💬 Ask Your Documents")

        st.caption(
            "The assistant retrieves relevant document chunks "
            "before generating an answer."
        )

        query = st.text_input(
            "Question",
            value=st.session_state.selected_question,
            placeholder=(
                "e.g. How many annual leave days "
                "do employees get?"
            ),
            label_visibility="collapsed",
        )

        ask_column, clear_column = st.columns(
            [3, 1]
        )

        with ask_column:

            ask_button = st.button(
                "🔍 Get Answer",
                type="primary",
                use_container_width=True,
            )

        with clear_column:

            clear_button = st.button(
                "Clear",
                use_container_width=True,
            )


        # -------------------------------------------------
        # Clear
        # -------------------------------------------------

        if clear_button:

            st.session_state.last_answer = None
            st.session_state.last_sources = []
            st.session_state.selected_question = ""

            st.rerun()


        # -------------------------------------------------
        # Ask Question
        # -------------------------------------------------

        if ask_button:

            if not query.strip():

                st.warning(
                    "Please enter a question."
                )

            else:

                try:

                    with st.spinner(
                        "🔎 Searching documents..."
                    ):

                        documents = retrieve_documents(
                            query=query,
                            top_k=5,
                        )


                    if not documents:

                        st.warning(
                            "No relevant information was "
                            "found in the available documents."
                        )

                    else:

                        with st.spinner(
                            "🤖 Generating answer..."
                        ):

                            answer = generate_answer(
                                query=query,
                                documents=documents,
                            )

                        st.session_state.last_answer = (
                            answer
                        )

                        st.session_state.last_sources = (
                            documents
                        )

                except Exception as error:

                    st.error(
                        f"Unable to answer the question: {error}"
                    )


        # -------------------------------------------------
        # Answer
        # -------------------------------------------------

        if st.session_state.last_answer:

            st.divider()

            st.markdown("#### 🤖 Assistant")

            with st.chat_message(
                "assistant",
                avatar="🤖",
            ):

                st.write(
                    st.session_state.last_answer
                )


            # -------------------------------------------------
            # Sources
            # -------------------------------------------------

            st.markdown("#### 📚 Retrieved Sources")

            for document in (
                st.session_state.last_sources
            ):

                source = document.metadata.get(
                    "source",
                    "Unknown source",
                )

                page = document.metadata.get(
                    "page"
                )

                score = document.metadata.get(
                    "similarity_score"
                )

                if page is not None:

                    source_label = (
                        f"{source} · Page {page + 1}"
                    )

                else:

                    source_label = source

                with st.expander(
                    f"📄 {source_label}"
                ):

                    if score is not None:

                        st.caption(
                            f"Semantic relevance: "
                            f"{score:.2f}"
                        )

                    st.write(
                        document.page_content
                    )


# =========================================================
# Footer
# =========================================================

st.markdown(
    """
    <div class="footer">
        Enterprise Knowledge Assistant
        · Gemini
        · Pinecone
        · LangChain
    </div>
    """,
    unsafe_allow_html=True,
)