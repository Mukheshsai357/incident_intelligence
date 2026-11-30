import json
from pathlib import Path

from rag.retrieval import search_similar_chunks
from rag.metadata_classifier import classify_query


EVAL_FILE = Path(__file__).parent / "retrieval_eval.json"


def load_evaluation_data():
    with open(EVAL_FILE, "r", encoding="utf-8") as file:
        return json.load(file)


def evaluate_retrieval(top_k=3):

    evaluation_data = load_evaluation_data()

    total_precision = 0
    total_recall = 0
    total_reciprocal_rank = 0

    for item in evaluation_data:

        question = item["question"]
        expected_sources = set(item["expected_sources"])

        metadata = classify_query(question)

        retrieved_chunks = search_similar_chunks(
            question,
            top_k=top_k,
            category=metadata["category"],
            subcategory=metadata["subcategory"]
        )

        print("\nRetrieved chunk details:")

        for chunk in retrieved_chunks:
            print(
                f"Source: {chunk.metadata['source']} | "
                f"Section: {chunk.metadata['section']} | "
                f"Distance: {chunk.distance:.4f}"
            )

        # Remove duplicate source names while preserving ranking
        retrieved_sources = list(dict.fromkeys(
            chunk.metadata["source"]
            for chunk in retrieved_chunks
        ))

        relevant_sources = [
            source for source in retrieved_sources
            if source in expected_sources
        ]

        precision = (
                        len(relevant_sources) / len(retrieved_sources)
                        if retrieved_sources else 0
                    )

        recall = len(
            set(relevant_sources)
        ) / len(expected_sources)

        reciprocal_rank = 0

        for rank, source in enumerate(retrieved_sources, start=1):
            if source in expected_sources:
                reciprocal_rank = 1 / rank
                break

        total_precision += precision
        total_recall += recall
        total_reciprocal_rank += reciprocal_rank

        print("\nQuestion:", question)
        print("Retrieved:", retrieved_sources)
        print("Expected:", list(expected_sources))
        print("Document-level Precision:", round(precision, 3))
        print("Document-level Recall:", round(recall, 3))
        print("Reciprocal Rank:", round(reciprocal_rank, 3))

    total_questions = len(evaluation_data)

    print("\n========== FINAL RESULTS ==========")
    print(
        "Document-level Precision:",
        round(total_precision / total_questions, 3)
    )

    print(
        "Document-level Recall:",
        round(total_recall / total_questions, 3)
    )

    print(
        "MRR:",
        round(total_reciprocal_rank / total_questions, 3)
    )


def evaluate_thresholds(thresholds=(0.5, 0.52, 0.55, 0.6)):

    evaluation_data = load_evaluation_data()

    results = {
        threshold: {"precision": 0, "recall": 0, "mrr": 0}
        for threshold in thresholds
    }

    for item in evaluation_data:

        question = item["question"]
        expected_sources = set(item["expected_sources"])

        metadata=classify_query(question)

        retrieved_chunks=search_similar_chunks(
            question,
            top_k=3,
            category=metadata["category"],
            subcategory=metadata["subcategory"]
        )

        for threshold in thresholds:

            filtered_chunks = [
                chunk for chunk in retrieved_chunks
                if chunk.distance <= threshold
            ]

            retrieved_sources = list(dict.fromkeys(
                chunk.metadata["source"]
                for chunk in filtered_chunks
            ))

            relevant_sources = (
                set(retrieved_sources) & expected_sources
            )

            precision = (
                len(relevant_sources) / len(retrieved_sources)
                if retrieved_sources else 0
            )

            recall = len(relevant_sources) / len(expected_sources)

            reciprocal_rank = 0

            for rank, source in enumerate(retrieved_sources, start=1):
                if source in expected_sources:
                    reciprocal_rank = 1 / rank
                    break

            results[threshold]["precision"] += precision
            results[threshold]["recall"] += recall
            results[threshold]["mrr"] += reciprocal_rank

    total_questions = len(evaluation_data)

    for threshold, metrics in results.items():

        print(f"\nThreshold: {threshold}")

        print(
            f"Precision: {metrics['precision'] / total_questions:.3f}"
        )

        print(
            f"Recall: {metrics['recall'] / total_questions:.3f}"
        )

        print(
            f"MRR: {metrics['mrr'] / total_questions:.3f}"
        )

if __name__ == "__main__":
    evaluate_thresholds()