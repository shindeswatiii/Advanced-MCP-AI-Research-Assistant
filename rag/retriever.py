
from pathlib import Path

from langchain_huggingface import HuggingFaceEmbeddings
from langchain_chroma import Chroma

PACKAGE_ROOT = Path(__file__).resolve().parent
VECTOR_PATH = PACKAGE_ROOT / "vectorstore"


def get_vectorstore():

    embeddings = HuggingFaceEmbeddings(
        model_name="sentence-transformers/all-MiniLM-L6-v2"
    )

    return Chroma(
        collection_name="company_knowledge",
        embedding_function=embeddings,
        persist_directory=str(VECTOR_PATH)
    )


def search_documents(question: str, k: int = 3):

    if not question.strip():
        return []

    vectorstore = get_vectorstore()

    results = vectorstore.similarity_search(
        question,
        k=k
    )

    return [
        {
            "content": doc.page_content,
            "source": doc.metadata.get("source", "Unknown")
        }
        for doc in results
    ]
