import json
from pathlib import Path

from app.rag.retriever import retrieve


PROJECT_ROOT = Path(__file__).resolve().parents[1]
EVAL_FILE = PROJECT_ROOT / "data/curriculum/retrieval_eval.json"


with open(EVAL_FILE, encoding="utf-8") as f:
    TEST_CASES = json.load(f)


if __name__ == "__main__":

    ranks = []

    for case in TEST_CASES:

        results = retrieve(
            query=case["query"],
            limit=5,
        )

        relevant_rank = None

        for rank, result in enumerate(results, start=1):
            if (
                result["subject"] == case["subject"]
                and result["chapter"] == case["chapter"]
                and result["section"] == case["expected_section"]
            ):
                relevant_rank = rank
                break

        if relevant_rank is not None:
            ranks.append(relevant_rank)

        print(
            f"{case['query']} -> "
            f"rank={relevant_rank}"
        )

    total = len(TEST_CASES)

    recall_at_1 = sum(rank <= 1 for rank in ranks) / total
    recall_at_3 = sum(rank <= 3 for rank in ranks) / total
    recall_at_5 = sum(rank <= 5 for rank in ranks) / total

    mrr = sum(
        1 / rank
        for rank in ranks
    ) / total

    print("\nRetrieval Metrics")
    print("-----------------")
    print(f"Queries:   {total}")
    print(f"Recall@1:  {recall_at_1:.2f}")
    print(f"Recall@3:  {recall_at_3:.2f}")
    print(f"Recall@5:  {recall_at_5:.2f}")
    print(f"MRR:       {mrr:.4f}")