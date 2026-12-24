import pandas as pd
from app.database import engine
from sqlalchemy import text


def load_readings():

    query = """
        SELECT
            "Reading_Time",
            "Water_Level_M",
            "Water_Level_Percentage"
        FROM "WATER_READING"
        ORDER BY "Reading_Time" ASC
    """

    with engine.connect() as connection:
        result = connection.execute(text(query))

        df = pd.DataFrame(
            result.fetchall(),
            columns=result.keys()
        )

    return df


if __name__ == "__main__":
    data = load_readings()

    print("Historical Water Readings:")
    print(data)

    print("\nNumber of readings:", len(data))
    