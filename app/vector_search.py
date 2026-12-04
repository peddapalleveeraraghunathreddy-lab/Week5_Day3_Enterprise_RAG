
import chromadb

from app.config import CHROMA_DIR, COLLECTION_NAME


client = chromadb.PersistentClient(
    path=str(CHROMA_DIR)
)

collection = client.get_collection(
    name=COLLECTION_NAME
)


def vector_search(query, k=3):

    total_documents = collection.count()

    if total_documents == 0:
        return []

    results = collection.query(
        query_texts=[query],
        n_results=min(k, total_documents),
        include=["documents", "metadatas", "distances"]
    )

    output = []

    for i in range(len(results["ids"][0])):

        output.append({
            "id": results["ids"][0][i],
            "document": results["documents"][0][i],
            "metadata": results["metadatas"][0][i],
            "score": float(results["distances"][0][i])
        })

    return output


if __name__ == "__main__":

    results = vector_search(
        "annual leave policy",
        k=3
    )

    for result in results:

        print("\nDocument:", result["document"])
        print("Source:", result["metadata"])
        print("Distance:", result["score"])
