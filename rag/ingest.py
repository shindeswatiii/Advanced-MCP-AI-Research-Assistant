
from pathlib import Path

from langchain_community.document_loaders import TextLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_chroma import Chroma

PACKAGE_ROOT = Path(__file__).resolve().parents[1]

DATA_PATH = PACKAGE_ROOT / "data" / "Company_policy.txt"
VECTOR_PATH = Path(__file__).resolve().parent / "vectorstore"


def ingest_documents():

    loader = TextLoader(
        str(DATA_PATH),
        encoding="utf-8"
    )

    documents = loader.load()

    splitter = RecursiveCharacterTextSplitter(
        chunk_size=500,
        chunk_overlap=100
    )

    chunks = splitter.split_documents(documents)

    embeddings = HuggingFaceEmbeddings(
        model_name="sentence-transformers/all-MiniLM-L6-v2"
    )

    Chroma.from_documents(
        documents=chunks,
        embedding=embeddings,
        persist_directory=str(VECTOR_PATH),
        collection_name="company_knowledge"
    )

    print(f"Successfully indexed {len(chunks)} chunks.")


if __name__ == "__main__":
    ingest_documents()
