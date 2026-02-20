import pandas as pd
from sklearn.linear_model import LinearRegression
import numpy as np
import matplotlib.pyplot as plt

# Load data
data = pd.read_csv("revenue.csv")

# Create month index
data["MonthIndex"] = np.arange(len(data))

# Features
X = data[["MonthIndex", "AdSpend"]]
y = data["Revenue"]

# Train model
model = LinearRegression()
model.fit(X, y)

# Predict next month
next_month_index = len(data)
next_month_adspend = 17000

prediction_input = [[next_month_index, next_month_adspend]]
predicted_revenue = model.predict(prediction_input)

print("Predicted Revenue for Next Month:", int(predicted_revenue[0]))

# Plot actual revenue
plt.plot(data["MonthIndex"], y)

# Plot predicted point
plt.scatter(next_month_index, predicted_revenue)

plt.xlabel("Month")
plt.ylabel("Revenue")
plt.title("Revenue Prediction Graph")

plt.show()
