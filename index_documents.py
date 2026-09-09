from hashlib import sha256
from pathlib import Path

from ingestion import load_document, split_documents
from pinecone_setup import create_index_if_not_exists, get_vector_store


def generate_chunk_id(source: str, content: str) -> str:
    """
    Generate a deterministic ID for a document chunk.
    """

    unique_text = f"{source}:{content}"

    return sha256(unique_text.encode("utf-8")).hexdigest()


def index_document(file_path: str | Path) -> int:
    """
    Load, chunk, and index a document into Pinecone.

    Returns:
        Number of chunks indexed.
    """

    path = Path(file_path)

    # Make sure the Pinecone index exists before indexing.
    create_index_if_not_exists()

    documents = load_document(path)
    chunks = split_documents(documents)

    for chunk in chunks:
        chunk_id = generate_chunk_id(
            source=path.name,
            content=chunk.page_content,
        )

        chunk.metadata["chunk_id"] = chunk_id

    vector_store = get_vector_store()

    vector_store.add_documents(
        documents=chunks,
        ids=[
            chunk.metadata["chunk_id"]
            for chunk in chunks
        ],
    )

    return len(chunks)


if __name__ == "__main__":

    file_path = "data/sample_documents/company_policy.txt"

    chunk_count = index_document(file_path)

    print(f"Successfully indexed {chunk_count} chunk(s).")