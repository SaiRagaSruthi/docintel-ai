
from pathlib import Path
from decimal import Decimal, InvalidOperation
import json
import time

from ocr_extraction import extract_text
from ai_extraction import extract_receipt


FIELDS = ["company", "date", "address", "total"]


def normalize(value, field):

    if value is None:
        return None

    text = " ".join(str(value).split()).casefold()

    if field == "total":
        try:
            return Decimal(text.replace(",", ""))

        except InvalidOperation:
            return text

    return text


def evaluate_dataset(folder):

    image_paths = sorted(
        Path(folder).glob("*.png")
    )

    if not image_paths:
        print("No receipt images found.")
        return

    correct = {field: 0 for field in FIELDS}

    results = []
    failures = 0

    start_time = time.perf_counter()

    for image_path in image_paths:

        print(f"Processing {image_path.name}...")

        with open(
            image_path.with_suffix(".json"),
            encoding="utf-8"
        ) as file:

            expected = json.load(file)

        try:

            # Extract text using OCR
            raw_text = extract_text(image_path)

            # Extract fields using local LLM
            predicted = extract_receipt(
                raw_text
            ).model_dump()

            field_results = {}

            # Compare AI predictions with ground truth
            for field in FIELDS:

                match = (
                    normalize(predicted.get(field), field)
                    ==
                    normalize(expected.get(field), field)
                )

                field_results[field] = match

                if match:
                    correct[field] += 1

            results.append({
                "document": image_path.name,
                "predicted": predicted,
                "expected": expected,
                "matches": field_results
            })

        except Exception as error:

            failures += 1

            results.append({
                "document": image_path.name,
                "error": str(error)
            })

    count = len(image_paths)

    print("\nEVALUATION REPORT")
    print("-" * 50)

    print(f"Documents evaluated: {count}")
    print(f"Processing failures: {failures}")

    for field in FIELDS:

        accuracy = correct[field] / count * 100

        print(f"{field}: {accuracy:.2f}%")

    overall_accuracy = (
        sum(correct.values()) / (count * len(FIELDS))
    ) * 100

    elapsed = time.perf_counter() - start_time

    print(f"Overall accuracy: {overall_accuracy:.2f}%")

    print(
        f"Average processing time: "
        f"{elapsed / count:.2f}s"
    )

    # Save detailed evaluation results
    output_dir = Path("data/results")

    output_dir.mkdir(
        parents=True,
        exist_ok=True
    )

    with open(
        output_dir / "evaluation_results.json",
        "w",
        encoding="utf-8"
    ) as file:

        json.dump(results, file, indent=4)

    print("Evaluation results saved successfully.")


if __name__ == "__main__":

    evaluate_dataset("data/dev")
