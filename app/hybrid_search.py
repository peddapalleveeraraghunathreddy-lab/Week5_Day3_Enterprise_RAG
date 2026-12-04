
from app.bm25_search import bm25_search
from app.vector_search import vector_search


def hybrid_search(query, k=3, weight=0.5):

    if not 0 <= weight <= 1:
        raise ValueError("Weight must be between 0 and 1")

    # Get BM25 results
    bm25_results = bm25_search(
        query,
        k=10
    )

    # Get Vector results
    vector_results = vector_search(
        query,
        k=10
    )

    # Reciprocal Rank Fusion
    rrf_scores = {}
    documents = {}

    # BM25 contribution
    for rank, result in enumerate(
        bm25_results,
        start=1
    ):

        doc_id = result["id"]

        score = weight / (60 + rank)

        rrf_scores[doc_id] = (
            rrf_scores.get(doc_id, 0) + score
        )

        documents[doc_id] = result

    # Vector contribution
    for rank, result in enumerate(
        vector_results,
        start=1
    ):

        doc_id = result["id"]

        score = (1 - weight) / (60 + rank)

        rrf_scores[doc_id] = (
            rrf_scores.get(doc_id, 0) + score
        )

        documents[doc_id] = result

    # Sort by combined score
    ranked_results = sorted(
        rrf_scores.items(),
        key=lambda item: item[1],
        reverse=True
    )

    final_results = []

    for doc_id, score in ranked_results[:k]:

        result = documents[doc_id].copy()

        result["rrf_score"] = score

        final_results.append(result)

    return final_results


if __name__ == "__main__":

    query = "annual leave policy"

    results = hybrid_search(
        query,
        k=3,
        weight=0.5
    )

    print("\n========== HYBRID SEARCH ==========")

    for result in results:

        print("\nDocument:", result["document"])

        print("Source:", result["metadata"])

        print("RRF Score:", result["rrf_score"])
