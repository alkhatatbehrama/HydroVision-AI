import joblib
from pathlib import Path
from sklearn.linear_model import LinearRegression
from ai.data_preparation import prepare_data


def train_model():

    df = prepare_data()

    X = df[["Hours_Passed"]]
    y = df["Water_Level_M"]

    model = LinearRegression()
    model.fit(X, y)
    model_path = Path(__file__).with_name("water_level_model.pkl")

    joblib.dump(model, model_path)

    print("Model saved successfully!")

    print("Model trained successfully!")

    future_hours = [[72], [96], [120]]

    predictions = model.predict(future_hours)

    print("\nPredicted Water Levels:")

    for hour, level in zip([72, 96, 120], predictions):
        print(f"After {hour} hours: {level:.2f} meters")

    return model


if __name__ == "__main__":
    train_model()
    