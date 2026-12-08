from pathlib import Path
from PIL import Image
import random
import shutil
import hashlib

BASE_DIR = Path(__file__).resolve().parent

SOURCE_DIR = BASE_DIR / "dataset_raw" / "dataset"
OUTPUT_DIR = BASE_DIR / "dataset_detection"

random.seed(42)

CLASS_MAP = {
    "freshapples": "apple",
    "freshbanana": "banana",
    "freshoranges": "orange",
    "rottenapples": "apple",
    "rottenbanana": "banana",
    "rottenoranges": "orange"
}

VALID_EXTENSIONS = {".jpg", ".jpeg", ".png", ".webp"}

seen_hashes = set()


def get_images(folder):
    images = []

    for path in sorted(folder.iterdir()):
        if not path.is_file():
            continue

        if path.suffix.lower() not in VALID_EXTENSIONS:
            continue

        try:
            with Image.open(path) as img:
                img.verify()

            images.append(path)

        except Exception:
            print("Invalid image:", path.name)

    random.shuffle(images)
    return images


def select_images(images, count):
    selected = []

    for path in images:
        if len(selected) >= count:
            break

        file_hash = hashlib.sha256(
            path.read_bytes()
        ).hexdigest()

        if file_hash in seen_hashes:
            continue

        seen_hashes.add(file_hash)
        selected.append((path, file_hash))

    if len(selected) < count:
        raise RuntimeError(
            f"Not enough unique images: {len(selected)}/{count}"
        )

    return selected


def copy_images(images, split, source_class):
    target_dir = OUTPUT_DIR / "images" / split

    for path, file_hash in images:
        new_name = (
            f"{source_class}_{file_hash}"
            f"{path.suffix.lower()}"
        )

        shutil.copy2(path, target_dir / new_name)


if OUTPUT_DIR.exists():
    raise SystemExit(
        "dataset_detection already exists. "
        "Stopped to avoid overwriting data."
    )

for split in ["train", "val", "test"]:
    (OUTPUT_DIR / "images" / split).mkdir(
        parents=True, exist_ok=True
    )

    (OUTPUT_DIR / "labels" / split).mkdir(
        parents=True, exist_ok=True
    )


# Select test images first
for source_class in CLASS_MAP:
    test_images = get_images(
        SOURCE_DIR / "test" / source_class
    )

    selected = select_images(test_images, 30)

    copy_images(selected, "test", source_class)


# Select train and validation images
for source_class in CLASS_MAP:
    train_images = get_images(
        SOURCE_DIR / "train" / source_class
    )

    selected = select_images(train_images, 170)

    copy_images(selected[:140], "train", source_class)
    copy_images(selected[140:], "val", source_class)

    print(
        f"{source_class}: "
        "140 train | 30 val | 30 test"
    )


print("\n========== DATASET SUMMARY ==========")

total = 0

for split in ["train", "val", "test"]:
    count = len(
        list((OUTPUT_DIR / "images" / split).iterdir())
    )

    total += count
    print(f"{split}: {count} images")

print(f"Total: {total} images")
print("Dataset location:", OUTPUT_DIR)
print("DONE!")