from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.documents import Document

from config import GOOGLE_API_KEY

# llm build (gemini)
def create_llm() -> ChatGoogleGenerativeAI:
    """
    Create the Gemini chat model used for answer generation.
    """

    if not GOOGLE_API_KEY:
        raise ValueError("GOOGLE_API_KEY is not configured.")

    return ChatGoogleGenerativeAI(
        model="gemini-3.6-flash",
        google_api_key=GOOGLE_API_KEY,
        temperature=0,
    )


#builds context
def build_context(documents: list[Document]) -> str:
    """
    Combine retrieved document chunks into a single context string.
    """

    if not documents:
        return ""

    context_parts = []

    for index, document in enumerate(documents, start=1):
        source = document.metadata.get("source", "Unknown source")

        page = document.metadata.get("page")

        if page is not None:
            source_info = f"{source}, page {page + 1}"
        else:
            source_info = source

        context_parts.append(
            f"[Source {index}: {source_info}]\n"
            f"{document.page_content}"
        )

    return "\n\n".join(context_parts)



# source formatting
def format_sources(documents: list[Document]) -> list[str]:
    """
    Format unique document sources for display.
    """

    if not documents:
        return []

    sources = []
    seen = set()

    for document in documents:

        source = document.metadata.get("source")

        if not source:
            source = "Unknown source"

        page = document.metadata.get("page")

        if page is not None:
            source_label = f"{source} — Page {page + 1}"
        else:
            source_label = source

        if source_label not in seen:

            sources.append(source_label)
            seen.add(source_label)

    return sources


# generates answer
def generate_answer(
    query: str,
    documents: list[Document],
) -> str:
    """
    Generate an answer using only the retrieved document context.
    """

    if not query or not query.strip():
        raise ValueError("Query cannot be empty.")

    context = build_context(documents)

    if not context:
        return (
            "I couldn't find relevant information in the available documents."
        )

    prompt = f"""
You are an enterprise knowledge assistant.

Answer the user's question using ONLY the information provided
in the context below.

Rules:
1. Do not use outside knowledge.
2. Do not invent or assume information.
3. If the context does not contain enough information to answer
   the question, clearly say that the information is not available
   in the provided documents.
4. Keep the answer concise and directly relevant.
5. Do not include source names, page numbers, citations, or
   references in your answer. Sources are displayed separately
   by the application.

Context:
--------------------
{context}
--------------------

User question:
{query.strip()}
"""

    llm = create_llm()

    try:
        response = llm.invoke(prompt)
    except Exception as error:
        raise RuntimeError(
            f"Failed to generate an answer with Gemini: {error}"
        ) from error

    if isinstance(response.content, str):
        return response.content

    if isinstance(response.content, list):
        text_parts = []

        for part in response.content:
            if isinstance(part, dict) and part.get("type") == "text":
                text_parts.append(part.get("text", ""))

        return "\n".join(text_parts).strip()

    return str(response.content)