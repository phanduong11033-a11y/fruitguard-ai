
from pathlib import Path
from ultralytics import YOLO
import yaml

BASE_DIR = Path(__file__).resolve().parent

OUTPUT_DIR = Path(
    r"D:\DevOps\DO_AN\BAO_CAO_TOT_NGHIEP\04_Training"
)

OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

models = {
    "classification_v1": "best.pt",
    "classification_v2": "best_v2.pt",
    "custom_detection": "best_detection.pt"
}

for name, filename in models.items():

    model_path = BASE_DIR / "models" / filename

    if not model_path.exists():
        print("Khong tim thay:", model_path)
        continue

    model = YOLO(str(model_path))

    yaml_path = OUTPUT_DIR / f"{name}_architecture.yaml"
    txt_path = OUTPUT_DIR / f"{name}_architecture.txt"

    with open(yaml_path, "w", encoding="utf-8") as file:
        yaml.safe_dump(
            model.model.yaml,
            file,
            sort_keys=False,
            allow_unicode=True
        )

    with open(txt_path, "w", encoding="utf-8") as file:
        file.write(f"MODEL: {name}\n")
        file.write(f"Task: {model.task}\n")
        file.write(f"Classes: {model.names}\n")
        file.write(
            f"File size: {model_path.stat().st_size} bytes\n"
        )

        file.write("\nMODEL ARCHITECTURE\n")
        file.write(str(model.model))

    print("Da xuat:", yaml_path)
    print("Da xuat:", txt_path)

    model.info(detailed=False)

print("\nHOAN THANH XUAT KIEN TRUC MO HINH")
