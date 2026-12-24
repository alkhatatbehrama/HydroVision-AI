from sqlalchemy import text
from datetime import datetime
from app.database import engine
import re
from datetime import datetime, date, timedelta


def get_latest_reading(dam_id=1):

    query = text("""
        SELECT
            "Water_Level_M",
            "Water_Level_Percentage",
            "Reading_Time"
        FROM "WATER_READING"
        WHERE "Dam_ID" = :dam_id
        ORDER BY "Reading_Time" DESC
        LIMIT 1
    """)

    with engine.connect() as connection:
        result = connection.execute(
            query,
            {"dam_id": dam_id}
        ).mappings().first()

    return dict(result) if result else None

def get_readings_history(dam_id=1, limit=5):

    query = text("""
        SELECT
            "Water_Level_M",
            "Water_Level_Percentage",
            "Reading_Time"
        FROM "WATER_READING"
        WHERE "Dam_ID" = :dam_id
        ORDER BY "Reading_Time" DESC
        LIMIT :limit
    """)

    with engine.connect() as connection:
        results = connection.execute(
            query,
            {
                "dam_id": dam_id,
                "limit": limit
            }
        ).mappings().all()

    return [dict(row) for row in results]

def get_active_alerts(dam_id=1):

    query = text("""
        SELECT
            "Alert_Type",
            "Message",
            "Created_At",
            "Status"
        FROM "ALERT"
        WHERE "Dam_ID" = :dam_id
          AND "Status" IN ('NEW', 'ACKNOWLEDGED')
        ORDER BY "Created_At" DESC
    """)

    with engine.connect() as connection:
        results = connection.execute(
            query,
            {"dam_id": dam_id}
        ).mappings().all()

    return [dict(row) for row in results]

def get_water_predictions(dam_id=1):

    query = text("""
        SELECT
            "Predicted_Level_M",
            "Predicted_Percentage",
            "Prediction_Date"
        FROM "ML_PREDICTION"
        WHERE "Dam_ID" = :dam_id
          AND "Prediction_Date" >= CURRENT_DATE
        ORDER BY "Prediction_Date" ASC
        LIMIT 3
    """)

    with engine.connect() as connection:
        results = connection.execute(
            query,
            {"dam_id": dam_id}
        ).mappings().all()

    return [dict(row) for row in results]

def get_prediction_for_date(dam_id, prediction_date):

    query = text("""
        SELECT
            "Predicted_Level_M",
            "Predicted_Percentage",
            "Prediction_Date"
        FROM "ML_PREDICTION"
        WHERE "Dam_ID" = :dam_id
          AND "Prediction_Date" = :prediction_date
        ORDER BY "Generated_At" DESC
        LIMIT 1
    """)

    with engine.connect() as connection:
        result = connection.execute(
            query,
            {
                "dam_id": dam_id,
                "prediction_date": prediction_date
            }
        ).mappings().first()

    return dict(result) if result else None

def recognize_intent(message):

    message = message.lower().strip()

    # Alerts
    if any(word in message for word in [
        "alert", "alerts", "warning", "warnings", "danger"
    ]):
        return "alerts"

    # Historical readings
    if any(word in message for word in [
        "history", "historical", "previous", "past", "readings"
    ]):
        return "history"

    # Predictions and date-related questions
    if any(word in message for word in [
        "predict", "prediction", "predictions",
        "forecast", "tomorrow", "future",
        "december", "january", "february",
        "march", "april", "may", "june",
        "july", "august", "september",
        "october", "november"
    ]):
        return "predictions"

    # Current water level
    if any(word in message for word in [
        "current", "latest", "now", "currently",
        "water level"
    ]):
        return "latest"

    return "unknown"

def chatbot_response(message, dam_id=1):

    intent = recognize_intent(message)

    # Current water level
    if intent == "latest":

        reading = get_latest_reading(dam_id)

        if not reading:
            return "There are no water readings available for this dam."

        return (
            f"The latest water level is "
            f"{reading['Water_Level_M']} meters "
            f"({reading['Water_Level_Percentage']}%). "
            f"Reading recorded at {reading['Reading_Time']}."
        )

    # Historical readings
    elif intent == "history":

        readings = get_readings_history(dam_id)

        if not readings:
            return "No historical readings are available."

        response = "Here are the latest water readings:\n"

        for reading in readings:
            response += (
                f"\n- {reading['Reading_Time']}: "
                f"{reading['Water_Level_M']} meters "
                f"({reading['Water_Level_Percentage']}%)"
            )

        return response

    # Active alerts
    elif intent == "alerts":

        alerts = get_active_alerts(dam_id)

        if not alerts:
            return "There are currently no active alerts for this dam."

        response = "Here are the active alerts:\n"

        for alert in alerts:
            response += (
                f"\n- {alert['Alert_Type']}: "
                f"{alert['Message']} "
                f"(Status: {alert['Status']})"
            )

        return response

    # Future predictions
    elif intent == "predictions":

        predictions = get_water_predictions(dam_id)

        message_lower = message.lower()

           # Check whether the user mentioned a specific date
        date_match = re.search(
            r"\b(january|february|march|april|may|june|july|"
            r"august|september|october|november|december)"
            r"\s+(\d{1,2})(?:,?\s+(\d{4}))?\b",
            message_lower
        )

        if date_match:

            month = date_match.group(1)
            day = int(date_match.group(2))
            year = int(date_match.group(3)) if date_match.group(3) else date.today().year

            try:
                prediction_date = datetime.strptime(
                    f"{month} {day} {year}",
                    "%B %d %Y"
                ).date()

            except ValueError:
                return "Please provide a valid date."

            prediction = get_prediction_for_date(
                dam_id, prediction_date
            )

            if not prediction:
                return (
                    f"No prediction is currently available "
                    f"for {prediction_date}."
                )

            return (
                f"The predicted water level for "
                f"{prediction['Prediction_Date']} was "
                f"{prediction['Predicted_Level_M']} meters "
                f"({prediction['Predicted_Percentage']}%)."
            )

        if not predictions:
            return "No future predictions are currently available."

        # Tomorrow's prediction
        if "tomorrow" in message_lower:

            tomorrow_date = date.today() + timedelta(days=1)

            tomorrow = next(
                (
                    prediction for prediction in predictions
                    if prediction["Prediction_Date"] == tomorrow_date
                ),
                None
            )

            if not tomorrow:
                return "No prediction is currently available for tomorrow."

            return (
                f"Tomorrow's predicted water level is "
                f"{tomorrow['Predicted_Level_M']} meters "
                f"({tomorrow['Predicted_Percentage']}%)."
            )

        # General predictions
        response = "Here are the predicted water levels:\n"

        for prediction in predictions:
            response += (
                f"\n- {prediction['Prediction_Date']}: "
                f"{prediction['Predicted_Level_M']} meters "
                f"({prediction['Predicted_Percentage']}%)"
            )

        return response

    # Unrelated questions
    else:
        return (
            "I'm HydroVision Assistant. "
            "I can only answer questions related to dam water levels, "
            "historical readings, alerts, and water predictions."
        )