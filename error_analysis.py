
import json
from pathlib import Path

results_path = Path(
    "data/results/baseline_evaluation.json"
)

with open(results_path, encoding="utf-8") as file:
    results = json.load(file)

fields = ["company", "date", "address", "total"]

for field in fields:

    print("\n" + "=" * 50)
    print(f"INCORRECT {field.upper()} PREDICTIONS")
    print("=" * 50)

    for record in results:

        if "error" in record:
            continue

        if not record["matches"][field]:

            print(f"\nDocument: {record['document']}")

            print(
                f"Expected: "
                f"{record['expected'].get(field)}"
            )

            print(
                f"Predicted: "
                f"{record['predicted'].get(field)}"
            )

            print("-" * 50)
