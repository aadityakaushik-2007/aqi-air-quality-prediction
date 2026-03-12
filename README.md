# Air Quality Monitoring and Prediction System

An IoT and Machine Learning based system for monitoring environmental
conditions and predicting Air Quality Index (AQI).

The project consists of two components:

1.  **Air Quality Data Collection** using environmental sensors and
    ThingSpeak cloud platform.
2.  **AQI Prediction System** using machine learning models trained on
    historical air pollution datasets.

------------------------------------------------------------------------

# System Architecture

Sensors → ESP8266 Node → ThingSpeak Cloud → Data Processing → Machine
Learning Models → AQI Prediction

------------------------------------------------------------------------

# Sensors Used

The IoT node collects environmental data using:

-   **PMS5003** -- Particulate matter sensor (PM2.5 / PM10)
-   **MQ Series Gas Sensor** -- Gas concentration proxy (CO / air
    pollutants)
-   **DHT11** -- Temperature and humidity sensor

Sensor readings are transmitted via **ESP8266 WiFi module** to the
**ThingSpeak cloud platform** for storage and visualization.

------------------------------------------------------------------------

# Machine Learning Pipeline

The predictive model is trained using an **AQI dataset containing
pollutant concentrations**.

### Features

Pollutant variables include:

PM2.5, PM10, NO, NO2, NOx, NH3, CO, SO2, O3, Benzene, Toluene

Temporal dependencies are captured using **lag features**:

PM2.5_lag1, PM2.5_lag2, PM2.5_lag3\
AQI_lag1, AQI_lag2, AQI_lag3

These allow the model to learn pollution trends over time.

------------------------------------------------------------------------

# Machine Learning Models

### 1. Current AQI Prediction

Model: **Random Forest Regressor**

Predicts AQI based on current pollutant concentrations.

### 2. Major Pollutant Identification

Model: **Decision Tree Regressor**

Uses feature importance to determine which pollutant contributes most to
AQI.

### 3. Next-Day AQI Forecast

Model: **Random Forest Regressor**

Uses lag features to forecast AQI for the next day.

------------------------------------------------------------------------

# Model Evaluation

Models are evaluated using:

-   **R² Score**
-   **Root Mean Squared Error (RMSE)**

These metrics measure prediction accuracy and generalization.

------------------------------------------------------------------------

# Repository Structure

aqi-air-quality-prediction │ ├── data │ └── processed_data.csv │ ├──
models │ └── aqi_complete_system.pkl │ ├── src │ ├── preprocess_data.py
│ ├── train_models.py │ └── predict.py │ ├── iot │ └──
esp8266_sensor_node.ino │ ├── requirements.txt └── README.md

------------------------------------------------------------------------

# Running the Project

### Install dependencies

pip install -r requirements.txt

### Train models

python train_models.py

### Run prediction interface

python predict.py

The CLI interface allows the user to:

-   Predict current AQI
-   Identify dominant pollutant
-   Forecast next-day AQI

------------------------------------------------------------------------

# Technologies Used

-   Python
-   Scikit-learn
-   Pandas
-   NumPy
-   ESP8266
-   ThingSpeak
-   Arduino IDE

------------------------------------------------------------------------

# Future Improvements

-   Real-time AQI prediction using live sensor data
-   API deployment for AQI prediction service
-   Visualization dashboard for pollution trends

------------------------------------------------------------------------

# Author

Aditya Kaushik\
Computer Engineering\
Thapar Institute of Engineering & Technology

GitHub: https://github.com/aadityakaushik-2007
