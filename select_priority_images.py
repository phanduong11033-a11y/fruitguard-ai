from pathlib import Path
import shutil
import random

BASE_DIR = Path(__file__).resolve().parent

DATASET_DIR = BASE_DIR / "dataset_detection"
OUTPUT_DIR = BASE_DIR / "priority_labeling"

IMAGE_DIR = DATASET_DIR / "images" / "train"
LABEL_DIR = DATASET_DIR / "labels" / "train"

random.seed(42)

VALID_EXTENSIONS = {
    ".jpg", ".jpeg", ".png", ".webp"
}

if OUTPUT_DIR.exists():
    raise SystemExit(
        "priority_labeling already exists!"
    )

OUTPUT_DIR.mkdir(parents=True)

total = 0

for group in ["rottenapples", "rottenoranges"]:

    candidates = []

    for image_path in sorted(IMAGE_DIR.iterdir()):

        if image_path.suffix.lower() not in VALID_EXTENSIONS:
            continue

        if not image_path.name.startswith(group + "_"):
            continue

        label_path = LABEL_DIR / (
            image_path.stem + ".txt"
        )

        if (
            not label_path.exists()
            or not label_path.read_text(
                encoding="utf-8"
            ).strip()
        ):
            candidates.append(image_path)

    selected = random.sample(
        candidates,
        min(10, len(candidates))
    )

    for image_path in selected:
        shutil.copy2(
            image_path,
            OUTPUT_DIR / image_path.name
        )

    total += len(selected)

    print(f"{group}: {len(selected)} images")

print("\n========== SUMMARY ==========")
print("Total:", total)
print("Location:", OUTPUT_DIR)
print("DONE!")