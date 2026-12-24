import joblib
from pathlib import Path
import pandas as pd

from datetime import timedelta
from sqlalchemy import text

from ai.data_preparation import prepare_data
from app.database import engine


MODEL_PATH = Path(__file__).with_name("water_level_model.pkl")

model = joblib.load(MODEL_PATH)

print("Saved ML model loaded successfully!")


def generate_predictions(dam_id=1):

    # Load historical readings
    df = prepare_data()

    MIN_REQUIRED_READINGS = 5

    if len(df) < MIN_REQUIRED_READINGS:
        print(
            f"Not enough historical data. "
            f"Required: {MIN_REQUIRED_READINGS}, "
            f"Available: {len(df)}."
        )
        return

    # Get the latest recorded time
    latest_hours = df["Hours_Passed"].max()
    latest_date = df["Reading_Time"].max()

    # Predict the next 1, 2, and 3 days
    future_hours = pd.DataFrame({
        "Hours_Passed": [
            latest_hours + 24,
            latest_hours + 48,
            latest_hours + 72
        ]
    })

    predictions = model.predict(future_hours)

    # Connect to the database
    with engine.begin() as connection:

        # Get the dam's maximum capacity
        dam = connection.execute(
            text('''
                SELECT "Maximum_Water_Level_M"
                FROM "DAM"
                WHERE "Dam_ID" = :dam_id
            '''),
            {"dam_id": dam_id}
        ).first()

        if not dam:
            raise ValueError("Dam not found.")

        max_level = float(dam[0])

        # Find our registered ML model
        ml_model = connection.execute(
            text('''
                SELECT "Model_ID"
                FROM "ML_MODEL"
                WHERE "Model_Name" = :name
                  AND "Model_Version" = :version
            '''),
            {
                "name": "HydroVision Linear Regression",
                "version": "1.0"
            }
        ).first()

        if not ml_model:
            raise ValueError("ML model not registered in database.")

        model_id = ml_model[0]

        print("\nFuture Water Level Predictions:")

        for day, level in zip([1, 2, 3], predictions):

            level = round(float(level), 2)

            if level < 0 or level > max_level:
                raise ValueError(
                    f"Prediction for day {day} is outside dam capacity."
                )

            percentage = round((level / max_level) * 100, 2)

            prediction_date = (
                latest_date + timedelta(days=day)
            ).date()

            # Avoid duplicate predictions for the same date
            connection.execute(
                text('''
                    DELETE FROM "ML_PREDICTION"
                    WHERE "Dam_ID" = :dam_id
                      AND "Model_ID" = :model_id
                      AND "Prediction_Date" = :prediction_date
                '''),
                {
                    "dam_id": dam_id,
                    "model_id": model_id,
                    "prediction_date": prediction_date
                }
            )

            # Save prediction in PostgreSQL
            connection.execute(
                text('''
                    INSERT INTO "ML_PREDICTION"
                    (
                        "Dam_ID",
                        "Model_ID",
                        "Predicted_Level_M",
                        "Predicted_Percentage",
                        "Prediction_Date"
                    )
                    VALUES (
                        :dam_id,
                        :model_id,
                        :level,
                        :percentage,
                        :prediction_date
                    )
                '''),
                {
                    "dam_id": dam_id,
                    "model_id": model_id,
                    "level": level,
                    "percentage": percentage,
                    "prediction_date": prediction_date
                }
            )

            print(
                f"Day {day}: {level:.2f} meters "
                f"({percentage:.2f}%) - Saved!"
            )

    print("\nAll predictions saved successfully!")


if __name__ == "__main__":
    generate_predictions()