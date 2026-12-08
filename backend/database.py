
import os
from pathlib import Path

import psycopg
from psycopg.rows import dict_row
from psycopg.types.json import Jsonb
from dotenv import load_dotenv


BASE_DIR = Path(__file__).resolve().parent
load_dotenv(BASE_DIR / ".env")


# Ket noi Database
def get_connection():
    return psycopg.connect(
        host=os.getenv("DB_HOST", "127.0.0.1"),
        port=int(os.getenv("DB_PORT", "5432")),
        dbname=os.getenv("DB_NAME"),
        user=os.getenv("DB_USER"),
        password=os.getenv("DB_PASSWORD"),
        connect_timeout=5,
        row_factory=dict_row
    )


# Kiem tra ket noi
def test_connection():
    with get_connection() as conn:
        with conn.cursor() as cursor:
            cursor.execute("""
                SELECT
                    current_database() AS database,
                    current_user AS username,
                    NOW() AS server_time
            """)

            print("Database connection successful!")
            print(cursor.fetchone())


# Luu ket qua AI
def save_prediction(result):
    with get_connection() as conn:
        with conn.cursor() as cursor:
            cursor.execute("""
                INSERT INTO prediction_history (
                    filename,
                    fruit_type,
                    quality,
                    fruit_confidence,
                    quality_confidence,
                    recommendation,
                    detections
                )
                VALUES (%s, %s, %s, %s, %s, %s, %s)
                RETURNING id, created_at
            """, (
                result["filename"][:255],
                result["fruit_type"],
                result["quality"],
                result["fruit_confidence"],
                result["confidence"],
                result["recommendation"],
                Jsonb(result.get("detections", []))
            ))

            saved = cursor.fetchone()

        conn.commit()

    return saved


# Lay lich su
def get_history(limit=50):
    with get_connection() as conn:
        with conn.cursor() as cursor:
            cursor.execute("""
                SELECT *
                FROM prediction_history
                ORDER BY created_at DESC, id DESC
                LIMIT %s
            """, (limit,))

            return cursor.fetchall()


# Lay chi tiet
def get_prediction(prediction_id):
    with get_connection() as conn:
        with conn.cursor() as cursor:
            cursor.execute("""
                SELECT *
                FROM prediction_history
                WHERE id = %s
            """, (prediction_id,))

            return cursor.fetchone()


# Xoa lich su
def delete_prediction(prediction_id):
    with get_connection() as conn:
        with conn.cursor() as cursor:
            cursor.execute("""
                DELETE FROM prediction_history
                WHERE id = %s
                RETURNING id
            """, (prediction_id,))

            deleted = cursor.fetchone()

        conn.commit()

    return deleted


# Thong ke
def get_statistics():
    with get_connection() as conn:
        with conn.cursor() as cursor:
            cursor.execute("""
                SELECT
                    COUNT(*) AS total,
                    COUNT(*) FILTER (
                        WHERE quality = 'fresh'
                    ) AS fresh,
                    COUNT(*) FILTER (
                        WHERE quality = 'rotten'
                    ) AS rotten,
                    COUNT(*) FILTER (
                        WHERE fruit_type = 'apple'
                    ) AS apple,
                    COUNT(*) FILTER (
                        WHERE fruit_type = 'banana'
                    ) AS banana,
                    COUNT(*) FILTER (
                        WHERE fruit_type = 'orange'
                    ) AS orange
                FROM prediction_history
            """)

            return cursor.fetchone()


if __name__ == "__main__":
    test_connection()
