
from database import get_connection


def init_db():

    with get_connection() as conn:

        with conn.cursor() as cursor:

            cursor.execute("""
                CREATE TABLE IF NOT EXISTS prediction_history (

                    id BIGSERIAL PRIMARY KEY,

                    filename VARCHAR(255) NOT NULL,

                    fruit_type VARCHAR(30) NOT NULL,

                    quality VARCHAR(30) NOT NULL,

                    fruit_confidence DOUBLE PRECISION NOT NULL
                        CHECK (fruit_confidence BETWEEN 0 AND 1),

                    quality_confidence DOUBLE PRECISION NOT NULL
                        CHECK (quality_confidence BETWEEN 0 AND 1),

                    recommendation TEXT,

                    detections JSONB NOT NULL DEFAULT '[]'::jsonb,

                    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()

                );
            """)

            cursor.execute("""
                CREATE INDEX IF NOT EXISTS
                idx_prediction_history_created_at
                ON prediction_history (created_at DESC);
            """)

        conn.commit()

    print("Database initialized successfully!")
    print("Table prediction_history is ready.")


if __name__ == "__main__":
    init_db()
