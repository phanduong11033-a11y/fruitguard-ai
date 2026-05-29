from fastapi import FastAPI, UploadFile, File
from ultralytics import YOLO
import shutil
import os
from fastapi.middleware.cors import CORSMiddleware
app = FastAPI()
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Load YOLO model
model = YOLO("models/best.pt")


@app.get("/")
def home():
    return {
        "message": "FruitGuard AI Backend Running"
    }


@app.get("/health")
def health():
    return {
        "status": "ok"
    }


@app.post("/predict")
async def predict(file: UploadFile = File(...)):

    os.makedirs("uploads", exist_ok=True)

    file_path = f"uploads/{file.filename}"

    with open(file_path, "wb") as buffer:
        shutil.copyfileobj(file.file, buffer)

    # predict classification
    results = model(file_path)

    result = results[0]

    probs = result.probs

    class_id = int(probs.top1)

    confidence = float(probs.top1conf)

    class_name = result.names[class_id]

    recommendation_map = {
        "fresh": "Nen su dung trong 3-5 ngay",
        "rotten": "Khong nen su dung"
    }

    return {
        "success": True,
        "filename": file.filename,
        "fruit_type": "apple",
        "quality": class_name,
        "confidence": round(confidence, 2),
        "recommendation": recommendation_map.get(
            class_name,
            "Khong co khuyen nghi"
        )
    }