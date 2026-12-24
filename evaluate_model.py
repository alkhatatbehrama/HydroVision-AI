import pandas as pd

from sklearn.linear_model import LinearRegression
from sklearn.ensemble import RandomForestRegressor
from sklearn.metrics import mean_absolute_error, r2_score


def evaluate_model():

    df = pd.read_csv("ai/simulated_water_readings.csv")

    X = df[["Hours_Passed"]]
    y = df["Water_Level_M"]

    # Chronological split: 48 training, 12 testing
    X_train = X.iloc[:48]
    X_test = X.iloc[48:]

    y_train = y.iloc[:48]
    y_test = y.iloc[48:]

    # Model 1: Linear Regression
    linear_model = LinearRegression()
    linear_model.fit(X_train, y_train)

    linear_predictions = linear_model.predict(X_test)

    # Model 2: Random Forest Regression
    random_forest = RandomForestRegressor(
        n_estimators=100,
        random_state=42
    )

    random_forest.fit(X_train, y_train)

    forest_predictions = random_forest.predict(X_test)

    # Model 3: Baseline
    baseline_predictions = [
        y_train.iloc[-1]
    ] * len(y_test)

    # Calculate evaluation metrics
    models = {
        "Linear Regression": linear_predictions,
        "Random Forest": forest_predictions,
        "Baseline": baseline_predictions
    }

    results = {}

    print("\nModel Comparison")
    print("================")

    for name, predictions in models.items():

        mae = mean_absolute_error(y_test, predictions)
        r2 = r2_score(y_test, predictions)

        results[name] = mae

        print(f"\n{name}:")
        print(f"MAE: {mae:.4f} meters")
        print(f"R²: {r2:.4f}")

    # Compare models
    print("\nFinal Comparison")
    print("================")

    best_model = min(results, key=results.get)

    print(f"Lowest prediction error: {best_model}")
    print(f"MAE: {results[best_model]:.4f} meters")


if __name__ == "__main__":
    evaluate_model()