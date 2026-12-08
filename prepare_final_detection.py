from pathlib import Path
from collections import Counter
import shutil
import math

BASE_DIR = Path(__file__).resolve().parent

SOURCE = BASE_DIR / "dataset_detection"
OUTPUT = BASE_DIR / "dataset_detection_final"

EXTENSIONS = {".jpg", ".jpeg", ".png", ".webp"}

stats = Counter()
group_stats = Counter()

if OUTPUT.exists():
    raise SystemExit(
        "dataset_detection_final already exists!"
    )


def valid_label(label_path):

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
            class_id = int(parts[0])
            x, y, w, h = map(float, parts[1:])
        except ValueError:
            return False

        if class_id not in [0, 1, 2]:
            return False

        if not all(
            math.isfinite(v) for v in [x, y, w, h]
        ):
            return False

        if not (0 <= x <= 1 and 0 <= y <= 1):
            return False

        if not (0 < w <= 1 and 0 < h <= 1):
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


for split in ["train", "val", "test"]:

    image_dir = SOURCE / "images" / split
    label_dir = SOURCE / "labels" / split

    out_images = OUTPUT / "images" / split
    out_labels = OUTPUT / "labels" / split

    out_images.mkdir(parents=True, exist_ok=True)
    out_labels.mkdir(parents=True, exist_ok=True)

    for image_path in sorted(image_dir.iterdir()):

        if image_path.suffix.lower() not in EXTENSIONS:
            continue

        label_path = label_dir / (
            image_path.stem + ".txt"
        )

        if not valid_label(label_path):

            stats["excluded"] += 1

            if label_path.exists():
                print("INVALID:", label_path.name)

            continue

        shutil.copy2(
            image_path,
            out_images / image_path.name
        )

        shutil.copy2(
            label_path,
            out_labels / label_path.name
        )

        stats[split] += 1

        group = image_path.name.split("_")[0]
        group_stats[(split, group)] += 1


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

print("\n========== FINAL DATASET ==========")

for split in ["train", "val", "test"]:
    print(f"{split}: {stats[split]} images")

total = sum(
    stats[s] for s in ["train", "val", "test"]
)

print("Total:", total)
print("Excluded:", stats["excluded"])

print("\n========== CLASS DISTRIBUTION ==========")

for (split, group), count in sorted(
    group_stats.items()
):
    print(f"{split} | {group}: {count}")

print("\nLocation:", OUTPUT)
print("DONE!")