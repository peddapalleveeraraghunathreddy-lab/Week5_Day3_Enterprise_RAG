
import csv
from pathlib import Path

from app.bm25_search import bm25_search
from app.vector_search import vector_search
from app.hybrid_search import hybrid_search

from app.hybrid_search import hybrid_search

TEST_QUESTIONS = [
    {
        "question": "What is the annual leave policy?",
        "expected": "leave_policy.pdf"
    },
    {
        "question": "What is the work from home policy?",
        "expected": "work_from_home_policy.pdf"
    },
    {
        "question": "Explain employee code of conduct.",
        "expected": "employee_code_of_conduct.pdf"
    },
    {
        "question": "How many casual leave days are provided?",
        "expected": "leave_policy.pdf"
    },
    {
        "question": "What is the sick leave entitlement?",
        "expected": "leave_policy.pdf"
    },
    {
        "question": "Who approves work from home requests?",
        "expected": "work_from_home_policy.pdf"
    },
    {
        "question": "How should employees protect confidential information?",
        "expected": "employee_code_of_conduct.pdf"
    },
    {
        "question": "What are the requirements for remote employees?",
        "expected": "work_from_home_policy.pdf"
    },
    {
        "question": "What behavior is prohibited in the company?",
        "expected": "employee_code_of_conduct.pdf"
    },
    {
        "question": "How should planned leave be coordinated?",
        "expected": "leave_policy.pdf"
    }
]


def check_hit(results, expected):

    return any(
        result["metadata"]["source"] == expected
        for result in results[:3]
    )


def main():

    rows = []

    bm25_hits = 0
    vector_hits = 0
    hybrid_hits = 0

    for item in TEST_QUESTIONS:

        question = item["question"]
        expected = item["expected"]

        bm25_results = bm25_search(question, k=3)

        vector_results = vector_search(question, k=3)

        hybrid_results = hybrid_search(
            question,
            k=3,
            weight=0.5
        )

        bm25_hit = check_hit(bm25_results, expected)
        vector_hit = check_hit(vector_results, expected)
        hybrid_hit = check_hit(hybrid_results, expected)

        bm25_hits += bm25_hit
        vector_hits += vector_hit
        hybrid_hits += hybrid_hit

        rows.append({
            "Question": question,
            "Expected Source": expected,
            "BM25 Hit": "Y" if bm25_hit else "N",
            "Vector Hit": "Y" if vector_hit else "N",
            "Hybrid Hit": "Y" if hybrid_hit else "N"
        })

        print("\nQuestion:", question)
        print("Expected:", expected)
        print("BM25:", bm25_hit)
        print("Vector:", vector_hit)
        print("Hybrid:", hybrid_hit)

    output_dir = Path("results")
    output_dir.mkdir(exist_ok=True)

    with open(
        output_dir / "search_results.csv",
        "w",
        newline="",
        encoding="utf-8"
    ) as file:

        writer = csv.DictWriter(
            file,
            fieldnames=rows[0].keys()
        )

        writer.writeheader()
        writer.writerows(rows)

    print("\n========== HIT RATE @3 ==========")

    print(f"BM25: {bm25_hits}/10")
    print(f"Vector: {vector_hits}/10")
    print(f"Hybrid: {hybrid_hits}/10")

    print("\nResults saved to results/search_results.csv")


if __name__ == "__main__":
    main()


def evaluate_weights():
    questions = [
        "What is the annual leave policy?",
        "What is the work from home policy?",
        "Explain employee code of conduct.",
        "How many casual leave days are provided?",
        "What is the sick leave entitlement?",
        "Who approves work from home requests?",
        "How should employees protect confidential information?",
        "What are the requirements for remote employees?",
        "What behavior is prohibited in the company?",
        "How should planned leave be coordinated?"
    ]

    expected_sources = [
        "leave_policy.pdf",
        "work_from_home_policy.pdf",
        "employee_code_of_conduct.pdf",
        "leave_policy.pdf",
        "leave_policy.pdf",
        "work_from_home_policy.pdf",
        "employee_code_of_conduct.pdf",
        "work_from_home_policy.pdf",
        "employee_code_of_conduct.pdf",
        "leave_policy.pdf"
    ]

    print("\n========== WEIGHT COMPARISON ==========")

    for weight in [i / 10 for i in range(11)]:
        correct = 0

        for question, expected in zip(questions, expected_sources):
            results = hybrid_search(question, k=3, weight=weight)

            if any(
                result["metadata"].get("source") == expected
                for result in results
            ):
                correct += 1

        hit_rate = correct / len(questions) * 100
        print(
            f"BM25 Weight: {weight:.1f} | "
            f"Vector Weight: {1-weight:.1f} | "
            f"Hit Rate: {correct}/10 ({hit_rate:.0f}%)"
        )


if __name__ == "__main__":
    evaluate_weights()
