import pandas as pd
from ai.data_loader import load_readings


def prepare_data():

    df = load_readings()

    # Convert the reading time into datetime format
    df["Reading_Time"] = pd.to_datetime(df["Reading_Time"])

    # Extract useful time information
    df["Hour"] = df["Reading_Time"].dt.hour
    df["Day"] = df["Reading_Time"].dt.day

    df["Hours_Passed"] = (
        df["Reading_Time"] - df["Reading_Time"].iloc[0]
    ).dt.total_seconds() / 3600

    # Display the prepared data
    print("Prepared Water Readings:")
    print(df)

    return df


if __name__ == "__main__":
    import pandas as pd

    prepare_data()
