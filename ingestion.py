from pathlib import Path

from langchain_community.document_loaders import PyPDFLoader, TextLoader
from langchain_core.documents import Document
from langchain_google_genai import GoogleGenerativeAIEmbeddings
from langchain_text_splitters import RecursiveCharacterTextSplitter

from config import GOOGLE_API_KEY


SUPPORTED_EXTENSIONS = {".pdf", ".txt"}


# ---------------------------------------------------------
# Document Loader
# ---------------------------------------------------------

def load_document(file_path: str | Path) -> list[Document]:
    """
    Load a PDF or TXT document and return LangChain Document objects.
    """

    path = Path(file_path)

    if not path.exists():
        raise FileNotFoundError(f"Document not found: {path}")

    if not path.is_file():
        raise ValueError(f"Path is not a file: {path}")

    extension = path.suffix.lower()

    if extension not in SUPPORTED_EXTENSIONS:
        raise ValueError(
            f"Unsupported file type: {extension}. "
            f"Supported types: {', '.join(SUPPORTED_EXTENSIONS)}"
        )

    if extension == ".pdf":
        loader = PyPDFLoader(str(path))
    else:
        loader = TextLoader(
            str(path),
            encoding="utf-8",
        )

    documents = loader.load()

    if not documents:
        raise ValueError(
            f"No content could be extracted from: {path.name}"
        )

    valid_documents = []

    for document in documents:
        document.metadata["source"] = path.name

        # Ignore blank pages or empty sections.
        if document.page_content.strip():
            valid_documents.append(document)

    if not valid_documents:
        raise ValueError(
            f"No readable content could be extracted from: {path.name}"
        )

    return valid_documents


# ---------------------------------------------------------
# Text Splitter
# ---------------------------------------------------------

def split_documents(documents: list[Document]) -> list[Document]:
    """
    Split loaded documents into smaller chunks while preserving metadata.
    """

    if not documents:
        raise ValueError("No documents were provided for splitting.")

    text_splitter = RecursiveCharacterTextSplitter(
        chunk_size=1000,
        chunk_overlap=150,
        separators=["\n\n", "\n", ". ", " ", ""],
    )

    chunks = text_splitter.split_documents(documents)

    if not chunks:
        raise ValueError("No chunks were created from the documents.")

    valid_chunks = [
        chunk
        for chunk in chunks
        if chunk.page_content.strip()
    ]

    if not valid_chunks:
        raise ValueError("All generated chunks are empty.")

    return valid_chunks


# ---------------------------------------------------------
# Google Gemini Embeddings
# ---------------------------------------------------------

def create_embeddings() -> GoogleGenerativeAIEmbeddings:
    """
    Create the Gemini embedding model used to convert text into vectors.
    """

    if not GOOGLE_API_KEY:
        raise ValueError("GOOGLE_API_KEY is not configured.")

    return GoogleGenerativeAIEmbeddings(
        model="gemini-embedding-001",
        google_api_key=GOOGLE_API_KEY,
        output_dimensionality=768,
    )