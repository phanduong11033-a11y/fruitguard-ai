from pathlib import Path
import random
import shutil

BASE = Path(__file__).resolve().parent

SOURCE = BASE / "dataset_detection"
OUTPUT = BASE / "dataset_detection_review"

GROUPS = [
    "freshapples",
    "freshbanana",
    "freshoranges",
    "rottenapples",
    "rottenbanana",
    "rottenoranges"
]

EXTENSIONS = {".jpg", ".jpeg", ".png", ".webp"}

random.seed(42)

if OUTPUT.exists():
    raise SystemExit("Review folder already exists!")

for split in ["val", "test"]:

    image_dir = SOURCE / "images" / split

    out_images = OUTPUT / "images" / split
    out_labels = OUTPUT / "labels" / split

    out_images.mkdir(parents=True)
    out_labels.mkdir(parents=True)

    (out_labels / "classes.txt").write_text(
        "apple\nbanana\norange\n",
        encoding="utf-8"
    )

    for group in GROUPS:

        candidates = [
            p for p in sorted(image_dir.iterdir())
            if p.suffix.lower() in EXTENSIONS
            and p.name.startswith(group + "_")
        ]

        selected = random.sample(candidates, 5)

        for image_path in selected:

            shutil.copy2(
                image_path,
                out_images / image_path.name
            )

        print(f"{split} | {group}: 5 images")

print("\n========== SUMMARY ==========")
print("Validation: 30 images")
print("Test: 30 images")
print("Total: 60 images")
print("Location:", OUTPUT)
print("DONE!")