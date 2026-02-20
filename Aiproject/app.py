from flask import Flask, request, render_template
import pandas as pd
from sklearn.linear_model import LinearRegression
import numpy as np
import json

app = Flask(__name__)

@app.route("/", methods=["GET", "POST"])
def home():
    prediction = None
    profit = None
    margin = None
    recommendation = None
    labels = []
    values = []

    if request.method == "POST":
        try:
            # Safe file handling
            file = request.files.get("file")

            if not file or file.filename == "":
                raise Exception("Please upload a CSV file")

            adspend_input = float(request.form.get("adspend", 0))
            cost_input = float(request.form.get("cost", 0))

            data = pd.read_csv(file)

            if "Revenue" not in data.columns or "AdSpend" not in data.columns:
                raise Exception("CSV must contain Revenue and AdSpend columns")

            data["MonthIndex"] = np.arange(len(data))

            X = data[["MonthIndex", "AdSpend"]]
            y = data["Revenue"]

            model = LinearRegression()
            model.fit(X, y)

            next_month_index = len(data)
            prediction_input = [[next_month_index, adspend_input]]
            predicted_revenue = model.predict(prediction_input)

            prediction = int(predicted_revenue[0])

            profit = prediction - cost_input
            margin = round((profit / prediction) * 100, 2)

            if margin < 20:
                recommendation = "Low Profit Margin. Reduce costs."
            elif margin < 40:
                recommendation = "Moderate Margin. Optimize ads."
            else:
                recommendation = "Strong Margin. Scaling possible."

            labels = list(range(1, len(data) + 1)) + [len(data) + 1]
            values = list(data["Revenue"]) + [prediction]

        except Exception as e:
            prediction = f"Error: {str(e)}"

    return render_template(
        "index.html",
        prediction=prediction,
        profit=profit,
        margin=margin,
        recommendation=recommendation,
        labels=json.dumps(labels),
        values=json.dumps(values)
    )

if __name__ == "__main__":
    app.run(debug=True)