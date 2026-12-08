from pathlib import Path
from collections import Counter
import shutil
import math

BASE = Path(__file__).resolve().parent

FINAL = BASE / "dataset_detection_final"
REVIEW = BASE / "dataset_detection_review"
OUTPUT = BASE / "dataset_detection_ready"

EXTENSIONS = {".jpg", ".jpeg", ".png", ".webp"}

EXPECTED = {
    "train": 605,
    "val": 30,
    "test": 30
}

SOURCES = {
    "train": FINAL,
    "val": REVIEW,
    "test": REVIEW
}

stats = Counter()
class_stats = Counter()

errors = []
records = []
seen_images = set()


def check_label(label_path):

    if not label_path.exists():
        return False

    lines = label_path.read_text(
        encoding="utf-8"
    ).strip().splitlines()

    if not lines:
        return False

    for line in lines:

        parts = line.split()

        if len(parts) != 5:
            return False

        try:
            cls = int(parts[0])
            x, y, w, h = map(float, parts[1:])
        except ValueError:
            return False

        if cls not in [0, 1, 2]:
            return False

        if not all(
            math.isfinite(v) for v in [x, y, w, h]
        ):
            return False

        if not (
            0 <= x <= 1
            and 0 <= y <= 1
            and 0 < w <= 1
            and 0 < h <= 1
        ):
            return False

        eps = 0.00001

        if (
            x - w / 2 < -eps
            or y - h / 2 < -eps
            or x + w / 2 > 1 + eps
            or y + h / 2 > 1 + eps
        ):
            return False

    return True


if OUTPUT.exists():
    raise SystemExit(
        "dataset_detection_ready already exists!"
    )


# Validate all images and labels

for split, source in SOURCES.items():

    image_dir = source / "images" / split
    label_dir = source / "labels" / split

    for image_path in sorted(image_dir.iterdir()):

        if image_path.suffix.lower() not in EXTENSIONS:
            continue

        label_path = label_dir / (
            image_path.stem + ".txt"
        )

        if not check_label(label_path):

            errors.append(
                f"INVALID LABEL: {split}/{image_path.name}"
            )

            continue

        if image_path.stem in seen_images:

            errors.append(
                f"DUPLICATE IMAGE: {image_path.name}"
            )

            continue

        seen_images.add(image_path.stem)

        records.append(
            (split, image_path, label_path)
        )

        stats[split] += 1

        group = image_path.name.split("_")[0]

        class_stats[(split, group)] += 1


# Check expected counts

for split, expected in EXPECTED.items():

    if stats[split] != expected:

        errors.append(
            f"{split}: expected {expected}, "
            f"found {stats[split]}"
        )


if errors:

    print("\n========== ERRORS ==========")

    for error in errors:
        print(error)

    raise SystemExit(
        "Please fix errors before training."
    )


# Create output dataset

for split in SOURCES:

    (OUTPUT / "images" / split).mkdir(
        parents=True
    )

    (OUTPUT / "labels" / split).mkdir(
        parents=True
    )


for split, image_path, label_path in records:

    shutil.copy2(
        image_path,
        OUTPUT / "images" / split / image_path.name
    )

    shutil.copy2(
        label_path,
        OUTPUT / "labels" / split / label_path.name
    )


# Create YOLO configuration

yaml_content = """train: images/train
val: images/val
test: images/test

nc: 3

names:
  0: apple
  1: banana
  2: orange
"""

(OUTPUT / "data.yaml").write_text(
    yaml_content,
    encoding="utf-8"
)


# Print final summary

print("\n========== TRAINING DATASET ==========")

for split in ["train", "val", "test"]:
    print(f"{split}: {stats[split]} images")

print("Total:", sum(stats.values()))

print("\n========== CLASS DISTRIBUTION ==========")

for (split, group), count in sorted(
    class_stats.items()
):
    print(f"{split} | {group}: {count}")

print("\nLabel validation: PASSED")
print("Duplicate filename check: PASSED")
print("Location:", OUTPUT)
print("DONE!")