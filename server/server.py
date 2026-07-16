from playwright.sync_api import sync_playwright

def downloadDataset(crop_name):
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=False, slow_mo=70)
        page = browser.new_page()
        global per_kg_converter 
        per_kg_converter = 1
        
        print(crop_name)
        
        page.goto("https://www.macrotrends.net/charts/commodities")

        # Click the link and wait for navigation
        # with page.expect_navigation():
        if crop_name == "coffee":
            print("downloding coffee")
            page.locator("xpath=/html/body/div[1]/div[10]/h5/a").click()
        elif crop_name == "wheat":
            print("downloading wheat")
            page.locator("xpath=/html/body/div[1]/div[9]/h5/a").click()
            per_kg_converter = 27.22
        elif crop_name == "soybean":
            page.locator("xpath=/html/body/div[1]/div[6]/h5/a").click()
            per_kg_converter = 27.22
        elif crop_name == "corn":
            page.locator("xpath=/html/body/div[1]/div[7]/h5/a").click()         
            per_kg_converter = 25.40
        elif crop_name == "cotton":
            page.locator("xpath=/html/body/div[1]/div[8]/h5/a").click()        
        elif crop_name == "oats":
            page.locator("xpath=/html/body/div[1]/div[11]/h5/a").click()          
            per_kg_converter = 14.51
        else:
            print("Invalid crop picked")

        print("New URL:", page.url)

        pageIframe = page.frame_locator('//*[@id="chart_iframe"]')
        
        with page.expect_download() as download_info:
            pageIframe.locator('//*[@id="dataDownload"]').click()
        download = download_info.value
        
        download.save_as("D:/Mini Project (6th Sem)/server/data.csv")
        
        print("Button clicked")
        
        browser.close()


def deleteDataset():
    import os 
    file_path = "D:\Mini Project (6th Sem)\server\data.csv"
    
    if os.path.exists(file_path):
        os.remove(file_path)
        print("File deleted successfully.")
    else:
        print("File does not exist.")   
        
        
#LSTM MODEL 

from tensorflow import keras 
import pandas as pd
import numpy as np
from sklearn.preprocessing import StandardScaler
import matplotlib.pyplot as plt
import seaborn as sns
import os
from datetime import datetime 
from dateutil.relativedelta import relativedelta
from tensorflow.keras.optimizers import Adam

def buildModelAndPredict(days_in_future):
 
    data = pd.read_csv("data.csv",skiprows=15)
    # print(data.head())
    # print(data.describe())

    data['date'] = pd.to_datetime(data['date'])

    current_date = datetime.today()
    start_date = current_date - relativedelta(years=2)

    print(current_date)
    print(start_date)

    bounded_data = data.loc[
        (data['date'] > start_date) & 
        (data['date'] < current_date)
    ]

    print(bounded_data.tail())

    prices_values = bounded_data.filter([" value"])
    dataset = prices_values.values
    dataset_length = int(np.ceil(len(dataset) * 0.90))

    scaler = StandardScaler()
    scaled_data = scaler.fit_transform(dataset)

    training_data = scaled_data[:dataset_length]

    x_train , y_train = [], []

    for i in range(60, len(training_data)):
        x_train.append(training_data[i-60:i, 0])
        y_train.append(training_data[i, 0])

    x_train, y_train = np.array(x_train), np.array(y_train)

    print(x_train)

    x_train = x_train.reshape(x_train.shape[0], x_train.shape[1], 1)

    #Building model 

    model = keras.models.Sequential()
    model.add(keras.layers.LSTM(128, return_sequences=True, input_shape=(x_train.shape[1],1)))
    model.add(keras.layers.LSTM(128, return_sequences=False))
    model.add(keras.layers.Dense(128, activation="relu"))
    model.add(keras.layers.Dropout(0.5))
    model.add(keras.layers.Dense(1))

    model.summary()

    model.compile(optimizer=Adam(learning_rate=0.001), loss="mae", metrics=[keras.metrics.RootMeanSquaredError()])

    training  = model.fit(x_train, y_train, epochs=20, batch_size=32)

    test_data = scaled_data[dataset_length-60:]

    x_test , y_test = [], dataset[dataset_length:]

    for i in range(60, len(test_data)):
        x_test.append(test_data[i-60:i, 0])

    x_test = np.array(x_test)
    x_test = x_test.reshape(x_test.shape[0], x_test.shape[1], 1)

    predictions = model.predict(x_test)
    predictions = scaler.inverse_transform(predictions)

    #Plotting predictions 
    train = bounded_data[:dataset_length]
    test = bounded_data[dataset_length:]

    test = test.copy()

    test['Predictions'] = predictions

    # plt.figure(figsize=(12,8))
    # plt.plot(train['date'], train[' value'], label="Train(Actual)", color="cyan")
    # plt.plot(test['date'], test[' value'], label="Test", color="yellow")
    # plt.plot(test['date'], test['Predictions'], label="Predictions", color="red")
    # plt.show()

    prediction_window = np.array(scaled_data[-60:])
    global predicted_value

    for i in range (days_in_future):
        prediction_window_rs = prediction_window.reshape(1, 60, 1)
        predicted_value = model.predict(prediction_window_rs)
        prediction_window = np.append(prediction_window, predicted_value)
        prediction_window = prediction_window[1:]

    print("Expected value of coffee in the next week is : " , scaler.inverse_transform(predicted_value))
    global pvalue
    pvalue = float(scaler.inverse_transform(predicted_value)[0][0]) * 83 / 0.453592 / per_kg_converter
    pvalue = round(pvalue, 2)
    

from flask import Flask, jsonify, request
from flask_cors import CORS

app = Flask(__name__)
CORS(app, resources={r"/*": {"origins": "http://localhost:3000"}}, methods=["POST", "OPTIONS"], allow_headers=["Content-Type"])

@app.route("/price", methods=['POST'])
def price():
    user_data = request.json
    crop_chosen = user_data.get('choice')
    future_days = int(user_data.get('time'))
    
    downloadDataset(crop_chosen)
    buildModelAndPredict(future_days)
    deleteDataset()
    
    print(pvalue)
    return jsonify ({"price": pvalue})

@app.route("/price", methods=['GET'])
def default_price():
    return jsonify ({"price": 0})

if __name__ == "__main__":
    app.run(debug=True)