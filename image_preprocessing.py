
from PIL import Image, ImageOps, ImageFilter
from pathlib import Path
import pytesseract


def preprocess_image(image_path):

    # Read the original image
    image = Image.open(image_path)

    # Convert image to grayscale
    image = ImageOps.grayscale(image)

    # Improve image contrast
    image = ImageOps.autocontrast(image)

    # Enlarge smaller images
    if image.width < 1000:
        scale = 1000 / image.width

        image = image.resize(
            (
                1000,
                int(image.height * scale)
            ),
            Image.Resampling.LANCZOS
        )

    # Improve text sharpness
    image = image.filter(ImageFilter.SHARPEN)

    return image


if __name__ == "__main__":

    image_path = Path("data/dev/receipt_000.png")

    original = Image.open(image_path)

    original_text = pytesseract.image_to_string(original)

    processed = preprocess_image(image_path)

    processed_text = pytesseract.image_to_string(processed)

    output_dir = Path("data/processed")
    output_dir.mkdir(parents=True, exist_ok=True)

    processed.save(output_dir / "receipt_000_processed.png")

    print("ORIGINAL OCR OUTPUT")
    print("-" * 50)
    print(original_text)

    print("\nPREPROCESSED OCR OUTPUT")
    print("-" * 50)
    print(processed_text)
