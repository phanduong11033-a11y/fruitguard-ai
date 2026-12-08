from pathlib import Path
from ultralytics import YOLO
from collections import Counter
import csv

BASE_DIR = Path(__file__).resolve().parent

DATASET_DIR = BASE_DIR / "dataset_detection"
MODEL_PATH = BASE_DIR / "backend" / "yolov8n.pt"

model = YOLO(str(MODEL_PATH))

CLASS_MAP = {
    "apple": 0,
    "banana": 1,
    "orange": 2
}

SOURCE_MAP = {
    "freshapples": "apple",
    "freshbanana": "banana",
    "freshoranges": "orange",
    "rottenapples": "apple",
    "rottenbanana": "banana",
    "rottenoranges": "orange"
}

VALID_EXTENSIONS = {
    ".jpg", ".jpeg", ".png", ".webp"
}

stats = Counter()
report = []

for split in ["train", "val", "test"]:

    image_dir = DATASET_DIR / "images" / split
    label_dir = DATASET_DIR / "labels" / split

    label_dir.mkdir(parents=True, exist_ok=True)

    images = sorted([
        p for p in image_dir.iterdir()
        if p.suffix.lower() in VALID_EXTENSIONS
    ])

    print(f"\nProcessing {split}: {len(images)} images")

    for index, image_path in enumerate(images, 1):

        source_class = image_path.stem.split("_")[0]
        expected_fruit = SOURCE_MAP[source_class]

        label_path = label_dir / (
            image_path.stem + ".txt"
        )

        # Khong ghi de nhan da ton tai
        if label_path.exists():
            stats["skipped"] += 1
            continue

        results = model(
            str(image_path),
            conf=0.15,
            device="cpu",
            verbose=False
        )

        labels = []

        for box in results[0].boxes:

            class_id = int(box.cls.item())
            fruit_name = model.names[class_id]

            # Chi lay loai trai cay phu hop
            # voi nhan classification goc
            if fruit_name != expected_fruit:
                continue

            new_class_id = CLASS_MAP[fruit_name]

            x, y, w, h = box.xywhn[0].tolist()

            labels.append(
                f"{new_class_id} "
                f"{x:.6f} {y:.6f} "
                f"{w:.6f} {h:.6f}"
            )

        if labels:
            label_path.write_text(
                "\n".join(labels) + "\n",
                encoding="utf-8"
            )

            status = "auto_labeled"
        else:
            # Khong tao nhan rong cho anh chua trai cay
            status = "needs_manual_label"

        stats[status] += 1

        report.append({
            "split": split,
            "filename": image_path.name,
            "expected_fruit": expected_fruit,
            "boxes": len(labels),
            "status": status
        })

        print(
            f"[{index}/{len(images)}] "
            f"{expected_fruit} | "
            f"{status} | boxes={len(labels)}"
        )

report_path = DATASET_DIR / "auto_label_report.csv"

if report:
    with open(
        report_path,
        "a",
        newline="",
        encoding="utf-8"
    ) as f:

        writer = csv.DictWriter(
            f,
            fieldnames=[
                "split",
                "filename",
                "expected_fruit",
                "boxes",
                "status"
            ]
        )

        if f.tell() == 0:
            writer.writeheader()

        writer.writerows(report)

print("\n========== AUTO LABEL SUMMARY ==========")
print("Auto labeled:", stats["auto_labeled"])
print("Needs manual label:", stats["needs_manual_label"])
print("Skipped:", stats["skipped"])
print("Total:", sum(stats.values()))
print("Report:", report_path)
print("DONE!")