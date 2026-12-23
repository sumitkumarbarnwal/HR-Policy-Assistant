
import json
import sys
from pathlib import Path

PROJECT_DIR = Path(__file__).resolve().parents[1]
SRC_DIR = PROJECT_DIR / "src"

sys.path.insert(0, str(SRC_DIR))

from retrieval import (
    HuggingFaceEmbeddings,
    get_connection,
    keyword_search,
    vector_search,
    hybrid_search
)

QUESTIONS_FILE = PROJECT_DIR / "eval" / "questions.json"

with open(QUESTIONS_FILE, "r", encoding="utf-8") as file:
    questions = json.load(file)


def calculate_metrics(results, relevant_sources):

    relevant_rank = None

    for rank, result in enumerate(results, start=1):

        if result["source"] in relevant_sources:
            relevant_rank = rank
            break

    recall = 1 if relevant_rank is not None else 0

    reciprocal_rank = (
        1 / relevant_rank if relevant_rank is not None else 0
    )

    return recall, reciprocal_rank


def evaluate():

    model = HuggingFaceEmbeddings(
        model_name="sentence-transformers/all-MiniLM-L6-v2"
    )

    conn = get_connection()

    methods = {
        "Keyword": [],
        "Vector": [],
        "Hybrid": []
    }

    try:

        for item in questions:

            question = item["question"]
            relevant_sources = item["relevant_sources"]

            keyword_results = keyword_search(
                question,
                conn,
                office="Bengaluru",
                employee_type="intern",
                top_k=5
            )

            vector_results = vector_search(
                question,
                model,
                conn,
                office="Bengaluru",
                employee_type="intern",
                top_k=5
            )

            hybrid_results = hybrid_search(
                question,
                model,
                conn,
                office="Bengaluru",
                employee_type="intern",
                top_k=5
            )

            all_results = {
                "Keyword": keyword_results,
                "Vector": vector_results,
                "Hybrid": hybrid_results
            }

            print("\nQuestion:", question)

            for method_name, results in all_results.items():

                recall, reciprocal_rank = calculate_metrics(
                    results,
                    relevant_sources
                )

                methods[method_name].append(
                    (recall, reciprocal_rank)
                )

                print(
                    method_name,
                    "Relevant results:",
                    recall,
                    "MRR contribution:",
                    round(reciprocal_rank, 4)
                )

    finally:
        conn.close()

    print("\n" + "=" * 60)
    print("RETRIEVAL COMPARISON")
    print("=" * 60)

    total = len(questions)

    for method_name, scores in methods.items():

        recall_at_5 = sum(score[0] for score in scores) / total
        mrr = sum(score[1] for score in scores) / total

        print("\nMethod:", method_name)
        print("Recall@5:", round(recall_at_5, 4))
        print("MRR:", round(mrr, 4))


if __name__ == "__main__":
    evaluate()
