import pandas as pd
import matplotlib.pyplot as plt


def visualize_data():

    df = pd.read_csv("ai/simulated_water_readings.csv")

    df["Reading_Time"] = pd.to_datetime(df["Reading_Time"])

    plt.figure(figsize=(12, 6))

    plt.plot(
        df["Reading_Time"],
        df["Water_Level_M"],
        marker="o",
        label="Simulated Water Level"
    )

    plt.title("Simulated Dam Water Level Over Time")
    plt.xlabel("Reading Date")
    plt.ylabel("Water Level (Meters)")

    plt.xticks(rotation=45)
    plt.grid(True)
    plt.legend()
    plt.tight_layout()

    plt.show()


if __name__ == "__main__":
    visualize_data()