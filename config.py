import os

from dotenv import load_dotenv

load_dotenv()


GOOGLE_API_KEY=os.getenv("GOOGLE_API_KEY")
PINECONE_API_KEY=os.getenv("PINECONE_API_KEY")
PINECONE_INDEX_NAME=os.getenv("PINECONE_INDEX_NAME")



def validate_config() -> None:
    """ Validate that all required environment variables are available. """\

    required_variables={
        "GOOGLE_API_KEY": GOOGLE_API_KEY,
        "PINECONE_API_KEY": PINECONE_API_KEY,
        "PINECONE_INDEX_NAME": PINECONE_INDEX_NAME
    }

    missing_variables=[
        name for name, value in required_variables.items()
        if not value
    ]


    if missing_variables:
        raise ValueError(
            "Missing required environment variables: "
            + ", ".join(missing_variables)
        )