
import os
from pathlib import Path

import pytesseract
from PIL import Image


def extract_text(image_path):

    mode = os.getenv("OCR_PSM", "6")

    with Image.open(image_path) as image:

        if mode == "default":
            return pytesseract.image_to_string(image)

        if mode not in ("3", "6", "11"):
            raise ValueError(f"Unsupported OCR mode: {mode}")

        config = f"--psm {mode}"

        text = pytesseract.image_to_string(
            image,
            config=config
        )

    return text


if __name__ == "__main__":

    image_path = Path("data/dev/receipt_000.png")

    extracted_text = extract_text(image_path)

    print("OCR MODE:", os.getenv("OCR_PSM", "6"))
    print("=" * 50)
    print(extracted_text)
