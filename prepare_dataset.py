
from pathlib import Path
from collections import Counter
from PIL import Image
import hashlib
import random
import shutil

BASE_DIR = Path(__file__).resolve().parent

SOURCE = BASE_DIR / "dataset_raw" / "dataset"
DEST = BASE_DIR / "dataset_v2_binary"

SEED = 42
VAL_RATIO = 0.2

random.seed(SEED)

EXTENSIONS = {".jpg", ".jpeg", ".png", ".webp"}

CLASS_MAP = {
    "freshapples": "fresh",
    "freshbanana": "fresh",
    "freshoranges": "fresh",
    "rottenapples": "rotten",
    "rottenbanana": "rotten",
    "rottenoranges": "rotten"
}

seen_hashes = set()
stats = Counter()

# Kiem tra thu muc nguon
if not SOURCE.exists():
    raise FileNotFoundError(SOURCE)

# Tranh ghi de dataset da xu ly
if DEST.exists():
    raise RuntimeError("Dataset dich da ton tai")

# Tao cau truc dataset
for split in ["train", "val", "test"]:
    for quality in ["fresh", "rotten"]:
        (DEST / split / quality).mkdir(
            parents=True,
            exist_ok=True
        )


def collect_images(folder):

    images = []

    for path in sorted(folder.rglob("*")):

        if not path.is_file():
            continue

        if path.suffix.lower() not in EXTENSIONS:
            continue

        # Kiem tra anh loi
        try:
            with Image.open(path) as img:
                img.verify()

            with Image.open(path) as img:
                img.load()

        except Exception:
            stats["invalid"] += 1
            continue

        # Kiem tra anh trung lap
        file_hash = hashlib.sha256(
            path.read_bytes()
        ).hexdigest()

        if file_hash in seen_hashes:
            stats["duplicate"] += 1
            continue

        seen_hashes.add(file_hash)

        images.append((path, file_hash))

    return images


def copy_images(images, split, source_class):

    quality = CLASS_MAP[source_class]

    for path, file_hash in images:

        filename = (
            f"{source_class}_{file_hash}"
            f"{path.suffix.lower()}"
        )

        target = DEST / split / quality / filename

        shutil.copy2(path, target)

        stats[f"{split}/{quality}"] += 1


# Xu ly test truoc de giu tap kiem thu
for source_class in CLASS_MAP:

    folder = SOURCE / "test" / source_class

    images = collect_images(folder)

    copy_images(images, "test", source_class)

    print(f"Test {source_class}: {len(images)}")


# Chia train thanh train va validation
for source_class in CLASS_MAP:

    folder = SOURCE / "train" / source_class

    images = collect_images(folder)

    random.shuffle(images)

    val_count = int(len(images) * VAL_RATIO)

    val_images = images[:val_count]
    train_images = images[val_count:]

    copy_images(train_images, "train", source_class)
    copy_images(val_images, "val", source_class)

    print(
        f"{source_class}: "
        f"train={len(train_images)}, "
        f"val={len(val_images)}"
    )


print("\n===== DATASET SUMMARY =====")

for key, value in sorted(stats.items()):
    print(f"{key}: {value}")

print("\nDONE!")
print(f"Dataset saved to: {DEST}")
