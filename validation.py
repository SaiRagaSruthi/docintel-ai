
import re
import json
from datetime import datetime
from decimal import Decimal

from ocr_extraction import extract_text
from ai_extraction import extract_receipt


def validate_receipt(receipt, raw_text):

    issues = []

    required_fields = [
        "company",
        "date",
        "address",
        "total"
    ]

    # Check for missing fields
    for field in required_fields:

        value = receipt.get(field)

        if value is None or not str(value).strip():
            issues.append(f"Missing field: {field}")

    # Validate transaction date
    if receipt.get("date"):

        valid_date = False

        date_formats = [
            "%d/%m/%Y",
            "%d/%m/%y",
            "%d-%m-%Y",
            "%d-%m-%y"
        ]

        for date_format in date_formats:
            try:
                datetime.strptime(
                    receipt["date"], date_format
                )
                valid_date = True
                break

            except ValueError:
                continue

        if not valid_date:
            issues.append("Invalid transaction date")

    # Validate extracted amount
    total = receipt.get("total")

    if total:

        if not re.fullmatch(r"\d+\.\d{2}", total):

            issues.append("Invalid total format")

        elif Decimal(total) == 0:

            issues.append("Zero total requires verification")

    # Check OCR text for conflicting totals
    candidates = set()

    for line in raw_text.splitlines():

        if re.search(r"\btotal\b", line, re.IGNORECASE):

            if re.search(
                r"sub\s*total|tax|discount|adjustment|items",
                line,
                re.IGNORECASE
            ):
                continue

            amounts = re.findall(
                r"(?<![\d.,])\d+(?:,\d{3})*\.\d{2}(?![\d.,])",
                line
            )

            for amount in amounts:

                candidates.add(
                    amount.replace(",", "")
                )

    if len(candidates) > 1:

        issues.append("Conflicting totals detected in OCR text")

    if total and candidates and total not in candidates:

        issues.append(
            "Extracted total does not match detected OCR totals"
        )

    return {
        "receipt": receipt,
        "validation_passed": len(issues) == 0,
        "review_required": True,
        "issues": issues,
        "detected_totals": sorted(candidates)
    }


if __name__ == "__main__":

    image_path = "data/dev/receipt_000.png"

    raw_text = extract_text(image_path)

    result = extract_receipt(raw_text)

    validation_result = validate_receipt(
        result.model_dump(),
        raw_text
    )

    print("\nVALIDATION REPORT")
    print("=" * 50)

    print(json.dumps(
        validation_result,
        indent=4
    ))
