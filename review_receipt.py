
import json
import sys
from pathlib import Path

from ocr_extraction import extract_text
from ai_extraction import extract_receipt
from validation import validate_receipt
from database import save_receipt


def review_receipt(image_path):

    raw_text = extract_text(image_path)

    ai_prediction = extract_receipt(
        raw_text
    ).model_dump()

    report = validate_receipt(
        ai_prediction,
        raw_text
    )

    print("\nAI PREDICTION")
    print("=" * 50)
    print(json.dumps(ai_prediction, indent=4))

    print("\nVALIDATION ISSUES")
    print("=" * 50)

    if report["issues"]:

        for issue in report["issues"]:
            print("-", issue)

    else:

        print("No validation warnings detected.")

    print("\nHUMAN VERIFICATION")
    print("=" * 50)
    print("Compare every field with the receipt image.")
    print("Enter a correction or press Enter to keep the value.")

    approved_receipt = {}

    for field in ["company", "date", "address", "total"]:

        predicted_value = ai_prediction.get(field) or ""

        correction = input(
            f"{field} [{predicted_value}]: "
        ).strip()

        approved_receipt[field] = (
            correction or predicted_value
        )

    # Validate corrected field formats
    corrected_report = validate_receipt(
        approved_receipt,
        ""
    )

    blocking_issues = [
        issue
        for issue in corrected_report["issues"]
        if issue != "Zero total requires verification"
    ]

    if blocking_issues:

        print("\nCannot approve receipt.")

        for issue in blocking_issues:
            print("-", issue)

        return

    print("\nFINAL REVIEW")
    print(json.dumps(approved_receipt, indent=4))

    confirmation = input(
        "\nConfirm all fields are correct and approve? (yes/no): "
    ).strip().lower()

    if confirmation != "yes":

        print("Receipt not approved. No data saved.")
        return

    saved = save_receipt(
        image_path,
        approved_receipt,
        ai_prediction,
        report["issues"]
    )

    if saved:

        print("\nReceipt approved successfully.")
        print("Record saved to SQLite database.")

    else:

        print("\nDuplicate receipt detected.")
        print("Record already exists in the database.")


if __name__ == "__main__":

    image_path = Path(
        sys.argv[1]
        if len(sys.argv) > 1
        else "data/dev/receipt_000.png"
    )

    review_receipt(image_path)
