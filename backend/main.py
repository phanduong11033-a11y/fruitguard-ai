
from fastapi import FastAPI, UploadFile, File, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from ultralytics import YOLO
from PIL import Image, ImageOps
from pathlib import Path
from uuid import uuid4
from threading import Lock

import shutil
import logging
import psycopg

from database import (
    get_connection,
    save_prediction,
    get_history,
    get_prediction,
    delete_prediction,
    get_statistics
)


# ==============================
# 1. FASTAPI
# ==============================

app = FastAPI(
    title="FruitGuard AI",
    description="AI Fruit Quality Detection System",
    version="2.0.0"
)

logger = logging.getLogger("uvicorn.error")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"]
)


# ==============================
# 2. CONFIGURATION
# ==============================

BASE_DIR = Path(__file__).resolve().parent

UPLOAD_DIR = BASE_DIR / "uploads"
UPLOAD_DIR.mkdir(exist_ok=True)


# ==============================
# 3. AI MODELS
# ==============================

fruit_model = YOLO(
    str(BASE_DIR / "models" / "best_detection.pt")
)

quality_model = YOLO(
    str(BASE_DIR / "models" / "best_v2.pt")
)

SUPPORTED_FRUITS = ["apple", "banana", "orange"]

model_lock = Lock()

print("Detection model loaded:", fruit_model.names)
print("Quality model loaded:", quality_model.names)


# ==============================
# 4. HOME
# ==============================

@app.get("/")
def home():
    return {
        "message": "FruitGuard AI Backend Running",
        "version": "2.0.0"
    }


# ==============================
# 5. HEALTH CHECK
# ==============================

@app.get("/health")
@app.get("/api/health")
def health():
    try:
        with get_connection() as conn:
            with conn.cursor() as cursor:
                cursor.execute("SELECT 1")
                cursor.fetchone()

        return {
            "status": "ok",
            "database": "connected",
            "ai_models": "loaded"
        }

    except psycopg.Error:
        logger.exception("Database health check failed")

        raise HTTPException(
            status_code=503,
            detail="Database unavailable"
        )


# ==============================
# 6. PREDICTION
# ==============================

@app.post("/predict")
def predict(file: UploadFile = File(...)):

    file_path = UPLOAD_DIR / f"{uuid4().hex}.img"

    try:

        # Save temporary image
        with open(file_path, "wb") as buffer:
            shutil.copyfileobj(file.file, buffer)

        # Read image
        try:
            with Image.open(file_path) as img:
                image = ImageOps.exif_transpose(img).convert("RGB")

        except (OSError, ValueError):
            raise HTTPException(
                status_code=400,
                detail="Invalid image file"
            )

        # Fruit detection
        with model_lock:
            detection_results = fruit_model(
                image,
                conf=0.25,
                imgsz=640,
                device="cpu",
                verbose=False
            )

        detections = []

        for box in detection_results[0].boxes:

            class_id = int(box.cls.item())
            fruit_name = fruit_model.names[class_id]
            confidence = float(box.conf.item())

            if fruit_name in SUPPORTED_FRUITS:

                detections.append({
                    "fruit_type": fruit_name,
                    "confidence": confidence,
                    "bbox": box.xyxy[0].tolist()
                })

        # No fruit detected
        if not detections:
            return {
                "success": False,
                "filename": file.filename,
                "fruit_type": "unknown",
                "quality": "unknown",
                "confidence": 0,
                "fruit_confidence": 0,
                "recommendation": "Khong nhan dien duoc trai cay",
                "detections": []
            }

        # Best detection
        best_detection = max(
            detections,
            key=lambda item: item["confidence"]
        )

        fruit_type = best_detection["fruit_type"]

        # Crop fruit
        x1, y1, x2, y2 = map(
            int,
            best_detection["bbox"]
        )

        x1 = max(0, x1)
        y1 = max(0, y1)
        x2 = min(image.width, x2)
        y2 = min(image.height, y2)

        if x2 <= x1 or y2 <= y1:
            raise HTTPException(
                status_code=422,
                detail="Invalid bounding box"
            )

        cropped_image = image.crop(
            (x1, y1, x2, y2)
        )

        # Quality classification
        with model_lock:
            quality_results = quality_model(
                cropped_image,
                imgsz=224,
                device="cpu",
                verbose=False
            )

        classification = quality_results[0]

        class_id = int(classification.probs.top1)

        quality = classification.names[class_id]

        quality_confidence = float(
            classification.probs.top1conf
        )

        recommendation_map = {
            "fresh": "Trai cay co ve ngoai con tuoi",
            "medium": "Nen kiem tra va su dung som",
            "rotten": "Khong nen su dung"
        }

        result = {
            "success": True,
            "filename": file.filename or "unknown",
            "fruit_type": fruit_type,
            "quality": quality,
            "confidence": round(quality_confidence, 4),
            "fruit_confidence": round(
                best_detection["confidence"], 4
            ),
            "recommendation": recommendation_map.get(
                quality,
                "Khong co khuyen nghi"
            ),
            "detections": detections
        }

        # Save prediction to PostgreSQL
        try:
            saved = save_prediction(result)

            result["id"] = saved["id"]
            result["created_at"] = saved["created_at"]

            logger.info(
                "Prediction saved: ID=%s",
                saved["id"]
            )

        except psycopg.Error:
            logger.exception("Failed to save prediction")

            raise HTTPException(
                status_code=503,
                detail="Cannot save prediction to database"
            )

        return result

    finally:
        file_path.unlink(missing_ok=True)


# ==============================
# 7. HISTORY
# ==============================

@app.get("/api/history")
def history(
    limit: int = Query(default=50, ge=1, le=100)
):
    try:
        records = get_history(limit)

        return {
            "success": True,
            "count": len(records),
            "data": records
        }

    except psycopg.Error:
        logger.exception("Cannot load history")

        raise HTTPException(
            status_code=503,
            detail="Database unavailable"
        )


# ==============================
# 8. HISTORY DETAIL
# ==============================

@app.get("/api/history/{prediction_id}")
def history_detail(prediction_id: int):

    try:
        record = get_prediction(prediction_id)

    except psycopg.Error:
        logger.exception("Cannot load prediction")

        raise HTTPException(
            status_code=503,
            detail="Database unavailable"
        )

    if record is None:
        raise HTTPException(
            status_code=404,
            detail="Prediction not found"
        )

    return {
        "success": True,
        "data": record
    }


# ==============================
# 9. DELETE HISTORY
# ==============================

@app.delete("/api/history/{prediction_id}")
def remove_history(prediction_id: int):

    try:
        deleted = delete_prediction(prediction_id)

    except psycopg.Error:
        logger.exception("Cannot delete prediction")

        raise HTTPException(
            status_code=503,
            detail="Database unavailable"
        )

    if deleted is None:
        raise HTTPException(
            status_code=404,
            detail="Prediction not found"
        )

    return {
        "success": True,
        "message": "Prediction deleted",
        "id": prediction_id
    }


# ==============================
# 10. STATISTICS
# ==============================

@app.get("/api/statistics")
def statistics():

    try:
        return {
            "success": True,
            "data": get_statistics()
        }

    except psycopg.Error:
        logger.exception("Cannot load statistics")

        raise HTTPException(
            status_code=503,
            detail="Database unavailable"
        )
