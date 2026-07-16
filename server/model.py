#Imports 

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

data = pd.read_csv("../coffee_data.csv",skiprows=15)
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

x_train.reshape(x_train.shape[0], x_train.shape[1], 1)

#Building model 

model = keras.models.Sequential()
model.add(keras.layers.LSTM(128, return_sequences=True, input_shape=(x_train.shape[1],1)))
model.add(keras.layers.LSTM(128, return_sequences=False))
model.add(keras.layers.Dense(128, activation="relu"))
model.add(keras.layers.Dropout(0.5))
model.add(keras.layers.Dense(1))

model.summary()

model.compile(optimizer=Adam(learning_rate=0.001), loss="mae", metrics=[keras.metrics.RootMeanSquaredError()])

training  = model.fit(x_train, y_train, epochs=50, batch_size=32)

test_data = scaled_data[dataset_length-60:]

x_test , y_test = [], dataset[dataset_length:]

for i in range(60, len(test_data)):
    x_test.append(test_data[i-60:i, 0])

x_test = np.array(x_test)
x_test.reshape(x_test.shape[0], x_test.shape[1], 1)

predictions = model.predict(x_test)
predictions = scaler.inverse_transform(predictions)

#Plotting predictions 
train = bounded_data[:dataset_length]
test = bounded_data[dataset_length:]

test = test.copy()

test['Predictions'] = predictions

plt.figure(figsize=(12,8))
plt.plot(train['date'], train[' value'], label="Train(Actual)", color="cyan")
plt.plot(test['date'], test[' value'], label="Test", color="yellow")
plt.plot(test['date'], test['Predictions'], label="Predictions", color="red")
plt.show()