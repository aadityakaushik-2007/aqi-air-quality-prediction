import pandas as pd
import numpy as np
import pickle
from sklearn.model_selection import train_test_split
from sklearn.tree import DecisionTreeRegressor
from sklearn.ensemble import RandomForestRegressor
from sklearn.metrics import r2_score, mean_squared_error

df = pd.read_csv("processed_data.csv")

if {"year", "month", "day"}.issubset(df.columns):
    df = df.sort_values(["year", "month", "day"])

pollutant_columns = [
    'PM2.5', 'PM10', 'NO', 'NO2', 'NOx',
    'NH3', 'CO', 'SO2', 'O3',
    'Benzene', 'Toluene'
]

for col in pollutant_columns:
    df[f"{col}_lag1"] = df[col].shift(1)
    df[f"{col}_lag2"] = df[col].shift(2)
    df[f"{col}_lag3"] = df[col].shift(3)

df["AQI_lag1"] = df["AQI"].shift(1)
df["AQI_lag2"] = df["AQI"].shift(2)
df["AQI_lag3"] = df["AQI"].shift(3)

df = df.dropna().copy()



lag_columns = [col for col in df.columns if "lag" in col]

X_current = df.drop(["AQI"] + lag_columns, axis=1)

y_current = df["AQI"]
X_train_c, X_test_c, y_train_c, y_test_c = train_test_split(
    X_current, y_current, test_size=0.2, random_state=42
)

#Decision Tree (To calculate Major Pollutant)
dtr = DecisionTreeRegressor(
    max_depth=8,
    random_state=42
)
dtr.fit(X_train_c, y_train_c)

#Random Forest (Accurate AQI)
rfr_current = RandomForestRegressor(
    n_estimators=200,
    max_depth=15,
    random_state=42,
    n_jobs=-1
)
rfr_current.fit(X_train_c, y_train_c)


lag_features = [col for col in df.columns if "lag" in col]

X_lag = df[lag_features]
y_lag = df["AQI"]

X_train_l, X_test_l, y_train_l, y_test_l = train_test_split(
    X_lag, y_lag, test_size=0.2, random_state=42
)

#Random Forest (Forcast AQI)
rfr_forecast = RandomForestRegressor(
    n_estimators=200,
    max_depth=10,
    random_state=42,
    n_jobs=-1
)
rfr_forecast.fit(X_train_l, y_train_l)


def evaluate_model(model, X_test, y_test, name):
    y_pred = model.predict(X_test)
    print(f"\n{name} Performance:")
    print("R2 Score:", r2_score(y_test, y_pred))
    print("RMSE:", np.sqrt(mean_squared_error(y_test, y_pred)))

evaluate_model(rfr_current, X_test_c, y_test_c, "Current AQI Random Forest")
evaluate_model(dtr, X_test_c, y_test_c, "Decision Tree (Major Pollutant)")
evaluate_model(rfr_forecast, X_test_l, y_test_l, "Next Day AQI Forecast")


print("\n================ SAMPLE TEST =================")

sample_current = X_test_c.iloc[0].to_dict()


# --- Predict Current AQI
predicted_aqi = rfr_current.predict(pd.DataFrame([sample_current]))[0]
print("\nPredicted Current AQI:", predicted_aqi)

# --- Major Pollutant Logic
pollutant_columns = [
    'PM2.5', 'PM10', 'NO', 'NO2', 'NOx',
    'NH3', 'CO', 'SO2', 'O3',
    'Benzene', 'Toluene'
]

dtr_importances = pd.Series(
    dtr.feature_importances_,
    index=X_current.columns
)

pollutant_contribution = {}

for col in pollutant_columns:
    if col in sample_current:
        pollutant_contribution[col] = (
            sample_current[col] * dtr_importances[col]
        )

major_pollutant = max(pollutant_contribution, key=pollutant_contribution.get)

print("Major Pollutant:", major_pollutant)

sample_forecast = X_lag.sample(1, random_state=42).iloc[0]


predicted_next_day = rfr_forecast.predict(
    pd.DataFrame([sample_forecast])
)[0]

print("Predicted Next Day AQI:", predicted_next_day)



models = {
    "current_aqi_model": rfr_current,
    "major_pollutant_model": dtr,
    "forecast_model": rfr_forecast
}

with open("aqi_complete_system.pkl", "wb") as f:
    pickle.dump(models, f)

print("\nAll models saved successfully as 'aqi_complete_system.pkl'")
