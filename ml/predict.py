import pickle
import pandas as pd

MODEL_PATH = "../model/aqi_complete_system.pkl"


def load_models():
    with open(MODEL_PATH, "rb") as f:
        return pickle.load(f)


def get_pollutant_input():

    pollutant_columns = [
        'PM2.5', 'PM10', 'NO', 'NO2', 'NOx',
        'NH3', 'CO', 'SO2', 'O3',
        'Benzene', 'Toluene'
    ]

    data = {}

    print("\nEnter pollutant values:")

    for col in pollutant_columns:
        val = float(input(f"{col}: "))
        data[col] = val

    return pd.DataFrame([data])


def get_lag_input():

    lag_columns = [
        'PM2.5_lag1','PM2.5_lag2','PM2.5_lag3',
        'PM10_lag1','PM10_lag2','PM10_lag3',
        'NO_lag1','NO_lag2','NO_lag3',
        'NO2_lag1','NO2_lag2','NO2_lag3',
        'NOx_lag1','NOx_lag2','NOx_lag3',
        'NH3_lag1','NH3_lag2','NH3_lag3',
        'CO_lag1','CO_lag2','CO_lag3',
        'SO2_lag1','SO2_lag2','SO2_lag3',
        'O3_lag1','O3_lag2','O3_lag3',
        'Benzene_lag1','Benzene_lag2','Benzene_lag3',
        'Toluene_lag1','Toluene_lag2','Toluene_lag3',
        'AQI_lag1','AQI_lag2','AQI_lag3'
    ]

    data = {}

    print("\nEnter lag values:")

    for col in lag_columns:
        val = float(input(f"{col}: "))
        data[col] = val

    return pd.DataFrame([data])


def predict_current_aqi(models):

    X = get_pollutant_input()

    prediction = models["current_aqi_model"].predict(X)[0]

    print("\nPredicted Current AQI:", prediction)


def predict_major_pollutant(models):

    X = get_pollutant_input()

    model = models["major_pollutant_model"]

    feature_importance = pd.Series(
        model.feature_importances_,
        index=X.columns
    )

    contributions = {}

    for col in X.columns:
        contributions[col] = X.iloc[0][col] * feature_importance[col]

    major = max(contributions, key=contributions.get)

    print("\nMajor Pollutant:", major)


def predict_next_day(models):

    X = get_lag_input()

    prediction = models["forecast_model"].predict(X)[0]

    print("\nPredicted Next Day AQI:", prediction)


def main():

    models = load_models()

    while True:

        print("\n==== AQI Prediction Menu ====")
        print("1. Predict Current AQI")
        print("2. Identify Major Pollutant")
        print("3. Forecast Next Day AQI")
        print("4. Exit")

        choice = input("Select option: ")

        if choice == "1":
            predict_current_aqi(models)

        elif choice == "2":
            predict_major_pollutant(models)

        elif choice == "3":
            predict_next_day(models)

        elif choice == "4":
            print("Exiting...")
            break

        else:
            print("Invalid choice")


if __name__ == "__main__":
    main()