from pathlib import Path
import shutil
from collections import Counter

BASE_DIR = Path(__file__).resolve().parent

DATASET_DIR = BASE_DIR / "dataset_detection"
OUTPUT_DIR = BASE_DIR / "manual_labeling"

VALID_EXTENSIONS = {
    ".jpg", ".jpeg", ".png", ".webp"
}

stats = Counter()

for split in ["train", "val", "test"]:

    image_dir = DATASET_DIR / "images" / split
    label_dir = DATASET_DIR / "labels" / split

    target_dir = OUTPUT_DIR / "images" / split

    target_dir.mkdir(parents=True, exist_ok=True)

    for image_path in sorted(image_dir.iterdir()):

        if image_path.suffix.lower() not in VALID_EXTENSIONS:
            continue

        label_path = label_dir / (
            image_path.stem + ".txt"
        )

        # Kiem tra anh chua co nhan hoac nhan rong
        if (
            not label_path.exists()
            or not label_path.read_text(
                encoding="utf-8"
            ).strip()
        ):

            shutil.copy2(
                image_path,
                target_dir / image_path.name
            )

            stats[split] += 1

print("\n========== MANUAL LABEL SUMMARY ==========")

for split in ["train", "val", "test"]:
    print(f"{split}: {stats[split]} images")

print("Total:", sum(stats.values()))
print("Location:", OUTPUT_DIR)
print("DONE!")
