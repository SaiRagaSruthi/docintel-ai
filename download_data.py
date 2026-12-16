
from datasets import load_dataset
from pathlib import Path
import json

DATASET = "jsdnrs/ICDAR2019-SROIE"


def download_receipts(split, count, folder):

    dataset = load_dataset(
        DATASET,
        split=f"{split}[:{count}]"
    )

    output = Path(folder)
    output.mkdir(parents=True, exist_ok=True)

    for index, item in enumerate(dataset):

        name = f"receipt_{index:03d}"

        item["image"].save(output / f"{name}.png")

        with open(
            output / f"{name}.json",
            "w",
            encoding="utf-8"
        ) as file:

            json.dump(item["entities"], file, indent=4)

    print(f"Downloaded {count} receipts into {folder}")


download_receipts("train", 10, "data/dev")
download_receipts("test", 30, "data/test")
