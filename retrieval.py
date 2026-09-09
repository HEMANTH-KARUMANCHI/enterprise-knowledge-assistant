from langchain_core.documents import Document

from pinecone_setup import get_vector_store


DEFAULT_SCORE_THRESHOLD = 0.40


def retrieve_documents(
    query: str,
    top_k: int = 5,
    score_threshold: float = DEFAULT_SCORE_THRESHOLD,
) -> list[Document]:
    """
    Retrieve relevant document chunks from Pinecone.

    Only documents whose similarity score meets the threshold
    are returned.
    """

    if not query or not query.strip():
        raise ValueError("Query cannot be empty.")

    if top_k <= 0:
        raise ValueError("top_k must be greater than zero.")

    if not 0 <= score_threshold <= 1:
        raise ValueError("score_threshold must be between 0 and 1.")

    vector_store = get_vector_store()

    try:
        results = vector_store.similarity_search_with_score(
            query=query.strip(),
            k=top_k,
        )
    except Exception as error:
        raise RuntimeError(
            f"Failed to retrieve documents from Pinecone: {error}"
        ) from error

    relevant_documents = []

    for document, score in results:

        if score >= score_threshold:
            document.metadata["similarity_score"] = score
            relevant_documents.append(document)

    return relevant_documents