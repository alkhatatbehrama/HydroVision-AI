import pandas as pd
import numpy as np
from datetime import datetime, timedelta


def generate_sample_data():

    start_time = datetime(2026, 11, 1, 8, 0)

    readings = []

    water_level = 50.0

    for i in range(60):

        # Simulate gradual water-level changes
        change = np.random.uniform(-0.5, 1.0)
        water_level += change

        water_level = max(20, min(water_level, 90))

        reading_time = start_time + timedelta(hours=24 * i)

        readings.append({
            "Reading_Time": reading_time,
            "Water_Level_M": round(water_level, 2),
            "Water_Level_Percentage": round(water_level, 2),
            "Hours_Passed": 24 * i
        })

    df = pd.DataFrame(readings)

    output_path = "ai/simulated_water_readings.csv"

    df.to_csv(output_path, index=False)

    print("Simulated dataset generated successfully!")
    print("Number of readings:", len(df))
    print("\nFirst 5 readings:")
    print(df.head())

    print("\nSaved to:", output_path)


if __name__ == "__main__":
    generate_sample_data()