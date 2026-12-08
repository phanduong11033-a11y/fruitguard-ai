
from pathlib import Path
from ultralytics import YOLO

BASE_DIR = Path(__file__).resolve().parent

models = {
    "Classification V1": "best.pt",
    "Classification V2": "best_v2.pt",
    "Custom Detection": "best_detection.pt"
}

for model_name, filename in models.items():
    model_path = BASE_DIR / "models" / filename

    print("\n" + "=" * 65)
    print("MODEL:", model_name)
    print("=" * 65)

    if not model_path.exists():
        print("Model file not found:", model_path)
        continue

    model = YOLO(str(model_path))

    print("File:", filename)
    print("Task:", model.task)
    print("Classes:", model.names)
    print("File size:", model_path.stat().st_size, "bytes")

    print("\nMODEL SUMMARY:")
    model.info(detailed=False)

    print("\nMODEL ARCHITECTURE:")
    print(model.model)
