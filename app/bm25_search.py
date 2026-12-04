
import chromadb
import re

from rank_bm25 import BM25Okapi
from app.config import CHROMA_DIR, COLLECTION_NAME


client = chromadb.PersistentClient(
    path=str(CHROMA_DIR)
)

collection = client.get_collection(
    name=COLLECTION_NAME
)


def tokenize(text):

    return re.findall(
        r"[a-zA-Z0-9-]+",
        text.lower()
    )


# Load all indexed documents
def build_bm25_index():

    data = collection.get(
        include=["documents", "metadatas"]
    )

    documents = data["documents"]
    metadatas = data["metadatas"]
    ids = data["ids"]

    if not documents:
        raise ValueError(
            "No documents found. Run ingestion first."
        )

    tokenized_documents = [
        tokenize(document)
        for document in documents
    ]

    bm25 = BM25Okapi(tokenized_documents)

    return bm25, documents, metadatas, ids


# BM25 search
def bm25_search(query, k=3):

    bm25, documents, metadatas, ids = (
        build_bm25_index()
    )

    query_tokens = tokenize(query)

    scores = bm25.get_scores(query_tokens)

    ranked_indices = sorted(
        range(len(scores)),
        key=lambda i: scores[i],
        reverse=True
    )

    results = []

    for index in ranked_indices[:k]:

        results.append({
            "id": ids[index],
            "document": documents[index],
            "metadata": metadatas[index],
            "score": float(scores[index])
        })

    return results


if __name__ == "__main__":

    results = bm25_search(
        "annual leave policy",
        k=3
    )

    for result in results:

        print("\nDocument:", result["document"])
        print("Source:", result["metadata"])
        print("Score:", result["score"])
