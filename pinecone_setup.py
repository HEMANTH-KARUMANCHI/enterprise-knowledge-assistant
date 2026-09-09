from pinecone import Pinecone, ServerlessSpec
from langchain_pinecone import PineconeVectorStore

from config import PINECONE_API_KEY, PINECONE_INDEX_NAME
from ingestion import create_embeddings


EMBEDDING_DIMENSION = 768


# ---------------------------------------------------------
# Pinecone Client
# ---------------------------------------------------------

def get_pinecone_client() -> Pinecone:
    """
    Create and return a Pinecone client.
    """

    if not PINECONE_API_KEY:
        raise ValueError("PINECONE_API_KEY is not configured.")

    return Pinecone(api_key=PINECONE_API_KEY)


# ---------------------------------------------------------
# Pinecone Index
# ---------------------------------------------------------

def create_index_if_not_exists() -> None:
    """
    Create the Pinecone index if it does not already exist.
    """

    if not PINECONE_INDEX_NAME:
        raise ValueError("PINECONE_INDEX_NAME is not configured.")

    pc = get_pinecone_client()

    if pc.has_index(PINECONE_INDEX_NAME):
        print(f"Index already exists: {PINECONE_INDEX_NAME}")
        return

    pc.create_index(
        name=PINECONE_INDEX_NAME,
        dimension=EMBEDDING_DIMENSION,
        metric="cosine",
        spec=ServerlessSpec(
            cloud="aws",
            region="us-east-1",
        ),
    )

    print(f"Created Pinecone index: {PINECONE_INDEX_NAME}")


# ---------------------------------------------------------
# Pinecone Vector Store
# ---------------------------------------------------------

def get_vector_store() -> PineconeVectorStore:
    """
    Return a LangChain Pinecone vector store connected
    to the existing Pinecone index.
    """

    if not PINECONE_INDEX_NAME:
        raise ValueError("PINECONE_INDEX_NAME is not configured.")

    embeddings = create_embeddings()

    return PineconeVectorStore(
        index_name=PINECONE_INDEX_NAME,
        embedding=embeddings,
        pinecone_api_key=PINECONE_API_KEY,
    )