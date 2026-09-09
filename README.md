# 📚 Enterprise Knowledge Assistant

A practical **Retrieval-Augmented Generation (RAG)** application that
allows users to upload enterprise PDF/TXT documents and ask
natural-language questions about them.

The application retrieves the most relevant document chunks from
**Pinecone** using semantic similarity and passes only the retrieved
context to **Google Gemini** to generate grounded answers.

> **Goal:** Demonstrate an end-to-end, production-oriented RAG workflow
> using Python, LangChain, Gemini, Pinecone, and Streamlit.
> Live Demo: https://khemanth-enterprise-rag.streamlit.app/

------------------------------------------------------------------------

## 🚀 Demo 

### Application

The Streamlit interface provides:

-   PDF/TXT document upload
-   Document indexing
-   Semantic question answering
-   Grounded Gemini responses
-   Retrieved source display
-   Page-level source information for PDFs
-   Similarity scores for retrieved chunks
-   Handling for insufficient or irrelevant context
-   Input and file validation

**Suggested GitHub screenshot:** Add a screenshot of the final Streamlit
interface here.

``` text
docs/
└── screenshots/
    └── app.png
```

Then replace this section with:

``` markdown
![Enterprise Knowledge Assistant](docs/screenshots/app.png)
```

------------------------------------------------------------------------

## 🧠 How the RAG Pipeline Works

``` text
                    DOCUMENT INGESTION

 PDF / TXT
    │
    ▼
Document Loader
    │
    ▼
Text Splitting
    │
    ▼
Gemini Embeddings
    │
    ▼
Pinecone Vector Database
    │
    │
    │
    ▼
──────────────────────────────────────────────

                    QUESTION ANSWERING

User Question
    │
    ▼
Query Embedding
    │
    ▼
Pinecone Similarity Search
    │
    ▼
Top Relevant Chunks
    │
    ▼
Grounded Prompt
    │
    ▼
Google Gemini
    │
    ▼
Answer + Retrieved Sources
```

The important design principle is that the LLM is not asked to answer
from general knowledge. It receives the retrieved document context and
is instructed to answer only from that context.

------------------------------------------------------------------------

## ✨ Features

### 📄 Document Ingestion

-   Upload PDF and TXT files
-   Extract text using PyPDF and TextLoader
-   Preserve document metadata
-   Preserve PDF page information
-   Split documents into overlapping chunks

### 🔎 Semantic Retrieval

-   Generate embeddings using `gemini-embedding-001`
-   Store vectors in Pinecone
-   Perform cosine-similarity search
-   Retrieve the top relevant chunks
-   Apply a similarity threshold to reduce irrelevant context

### 🤖 Grounded Generation

-   Generate responses using Google Gemini
-   Provide retrieved chunks as context
-   Instruct the model not to use outside knowledge
-   Explicitly handle insufficient context
-   Prevent the model from inventing unsupported information

### 📚 Source Transparency

For retrieved chunks, the application displays:

-   Source filename
-   PDF page number when available
-   Semantic relevance score
-   Retrieved chunk content

### 🛡️ Reliability

The application includes validation and error handling for:

-   Missing environment variables
-   Empty questions
-   Empty files
-   Unsupported file types
-   Oversized uploads
-   Document loading failures
-   Pinecone retrieval failures
-   Gemini generation failures
-   No relevant documents

------------------------------------------------------------------------

## 🛠️ Tech Stack

  Technology      Purpose
  --------------- ----------------------------------
  Python          Application development
  Streamlit       Interactive web interface
  LangChain       RAG application components
  Google Gemini   Embeddings and answer generation
  Pinecone        Vector database
  PyPDF           PDF text extraction
  python-dotenv   Environment variable management

### Main Models

**Embedding model**

``` text
gemini-embedding-001
```

Configured with a 768-dimensional output for the Pinecone index.

**Generation model**

``` text
gemini-3.6-flash
```

------------------------------------------------------------------------

## 📁 Project Structure

``` text
Enterprise_RAG_Assistant/
│
├── app.py
├── config.py
├── ingestion.py
├── retrieval.py
├── generation.py
├── pinecone_setup.py
├── index_documents.py
│
├── requirements.txt
├── .env.example
├── .gitignore
├── README.md
│
└── data/
    ├── sample_documents/
    │   └── company_policy.txt
    │
    └── uploads/
```

### File Responsibilities

  -----------------------------------------------------------------------
  File                                Responsibility
  ----------------------------------- -----------------------------------
  `app.py`                            Streamlit UI and application
                                      workflow

  `config.py`                         Environment configuration and
                                      validation

  `ingestion.py`                      Document loading, chunking, and
                                      embeddings

  `pinecone_setup.py`                 Pinecone client, index creation,
                                      and vector store

  `index_documents.py`                Document indexing and deterministic
                                      chunk IDs

  `retrieval.py`                      Semantic similarity search and
                                      relevance filtering

  `generation.py`                     Context construction, Gemini
                                      generation, and source formatting
  -----------------------------------------------------------------------

------------------------------------------------------------------------

## ⚙️ Installation

### 1. Clone the repository

``` bash
git clone https://github.com/YOUR_USERNAME/Enterprise_RAG_Assistant.git
cd Enterprise_RAG_Assistant
```

### 2. Create a virtual environment

Windows PowerShell:

``` powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
```

If PowerShell blocks activation, run:

``` powershell
Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser
```

Then activate the environment again.

### 3. Install dependencies

``` powershell
pip install -r requirements.txt
```

------------------------------------------------------------------------

## 🔐 Environment Variables

Create a `.env` file in the project root:

``` env
GOOGLE_API_KEY=your_google_api_key
PINECONE_API_KEY=your_pinecone_api_key
PINECONE_INDEX_NAME=enterprise-rag-index
```

### Important

Never commit `.env` or API keys to GitHub.

The repository includes `.env.example` so that required variables are
documented without exposing secrets.

------------------------------------------------------------------------

## 🌲 Pinecone Configuration

The application creates the configured Pinecone index automatically when
required.

Current vector configuration:

``` text
Dimension: 768
Metric: cosine
Cloud: AWS
Region: us-east-1
```

The embedding dimensionality and Pinecone index dimension must remain
consistent.

------------------------------------------------------------------------

## ▶️ Run the Application

Start Streamlit with:

``` powershell
streamlit run app.py
```

The application will open in your browser.

### Typical workflow

1.  Upload a PDF or TXT document.
2.  Click **Index Document**.
3.  Wait for document processing and embedding.
4.  Enter a question.
5.  Click **Get Answer**.
6.  Review the generated answer.
7.  Expand the retrieved sources to inspect the evidence used by the RAG
    pipeline.

------------------------------------------------------------------------

## 🧪 Example Questions

Using the included company policy sample:

### Question

``` text
How many annual leave days do employees get?
```

### Expected answer

``` text
Employees are entitled to 20 days of annual leave per calendar year.
```

Other useful questions:

``` text
How far in advance should annual leave be requested?

Who is responsible for approving leave requests?

When can emergency leave be requested?
```

### Out-of-context test

Ask something unrelated, for example:

``` text
What is the company's relocation policy?
```

The application should indicate that relevant information was not found
instead of confidently inventing an answer.

------------------------------------------------------------------------

## 🔬 RAG Design Decisions

### Why chunk documents?

Large documents are divided into smaller overlapping pieces so that
semantic search can retrieve focused sections instead of passing entire
documents to the LLM.

Current configuration:

``` text
Chunk size: 1000 characters
Chunk overlap: 150 characters
```

### Why embeddings?

Embeddings convert text into numerical vectors that capture semantic
meaning.

This allows questions and document chunks with similar meaning to be
compared even when they do not use exactly the same words.

### Why Pinecone?

Pinecone provides persistent vector storage and similarity search
instead of keeping vectors only in application memory.

### Why retrieve before generation?

The retrieval step supplies relevant evidence to the LLM.

``` text
Question
   ↓
Retrieve relevant chunks
   ↓
Provide chunks as context
   ↓
Generate grounded answer
```

This reduces the likelihood of unsupported answers compared with asking
the LLM to answer without document context.

------------------------------------------------------------------------

## 🛡️ Hallucination Control

The generation prompt instructs Gemini to:

-   Use only the retrieved context
-   Avoid outside knowledge
-   Avoid assumptions
-   Avoid invented information
-   State when the provided documents do not contain enough information

The retrieval layer also applies a similarity threshold so that weak
matches are not automatically passed to the generation model.

------------------------------------------------------------------------

## 🔁 Duplicate Indexing

Document chunks receive deterministic IDs generated from the source
filename and chunk content.

This means repeatedly indexing the same document does not blindly create
a new random ID for every chunk.

------------------------------------------------------------------------

## 📊 Current Scope

This project intentionally focuses on the core RAG workflow rather than
adding unnecessary infrastructure.

### Included

-   Document ingestion
-   Chunking
-   Embeddings
-   Vector database
-   Semantic retrieval
-   Relevance filtering
-   LLM generation
-   Source transparency
-   Streamlit interface
-   Error handling
-   Environment-based secrets

### Not included

-   Authentication
-   Multi-user access control
-   Agents
-   LangGraph workflows
-   Reranking models
-   Hybrid search
-   RAG evaluation frameworks
-   Kubernetes/microservices
-   Complex conversational memory

These can be added later if the application needs to scale beyond the
portfolio/demo scope.

------------------------------------------------------------------------

## 🔮 Possible Future Improvements

Potential extensions include:

-   Conversational chat history
-   Multi-document filtering
-   Metadata-based filtering
-   Hybrid keyword + semantic search
-   Reranking
-   Streaming Gemini responses
-   Document deletion
-   Persistent document management UI
-   Automated RAG evaluation
-   Authentication and role-based access
-   Cloud deployment

------------------------------------------------------------------------

## 🎯 Resume Project Description

**Enterprise Knowledge Assistant --- RAG Application**

> Built an end-to-end Retrieval-Augmented Generation application using
> Python, LangChain, Google Gemini, Pinecone, and Streamlit to enable
> semantic search and grounded question answering over enterprise
> PDF/TXT documents. Implemented document chunking, Gemini embeddings,
> vector similarity retrieval, relevance filtering, source metadata
> tracking, and hallucination-aware answer generation.

### Technologies

``` text
Python · LangChain · Gemini · Pinecone · Streamlit · RAG
```

------------------------------------------------------------------------

## 💬 Interview Talking Points

This project demonstrates practical understanding of:

-   What RAG is and why it is used
-   Document loaders
-   Recursive text splitting
-   Chunk size and overlap
-   Embeddings
-   Vector databases
-   Cosine similarity
-   Top-k retrieval
-   Relevance thresholds
-   Prompt grounding
-   Hallucination prevention
-   Metadata preservation
-   Source attribution
-   API error handling
-   Environment variable security
-   Streamlit application development

A simple explanation of the core pipeline:

> "I first split enterprise documents into smaller chunks and convert
> those chunks into embeddings. I store the embeddings in Pinecone. When
> a user asks a question, I embed the query and perform similarity
> search to retrieve the most relevant chunks. Those chunks are then
> passed as context to Gemini, which is instructed to answer only from
> the retrieved information. Finally, I display the answer along with
> the retrieved sources."

------------------------------------------------------------------------

## 📌 Project Highlights

``` text
End-to-end RAG pipeline
        ↓
Gemini embeddings
        ↓
Pinecone vector search
        ↓
Top-k retrieval + relevance threshold
        ↓
Grounded Gemini generation
        ↓
Source-aware Streamlit UI
```

The project demonstrates the complete path from **raw enterprise
documents → semantic retrieval → grounded AI response**.

------------------------------------------------------------------------

## 📜 License

This project is intended for educational, portfolio, and demonstration
purposes.
