from flask import Flask, render_template, request
import pickle
import pandas as pd

app = Flask(__name__)

# Load your trained model and encoders
model = pickle.load(open("model.pkl", "rb"))
encoders = pickle.load(open("encoders.pkl", "rb"))

@app.route('/')
def home():
    return render_template('index.html', prediction_text="", color="", form_data={})

@app.route('/predict', methods=['POST'])
def predict():
    try:
        # Collect form data
        data = {
            "Gender": request.form.get('Gender'),
            "Age": float(request.form.get('Age')),
            "Occupation": request.form.get('Occupation'),
            "Sleep Duration": float(request.form.get('Sleep_Duration')),
            "Quality of Sleep": float(request.form.get('Quality_of_Sleep')),
            "Physical Activity Level": float(request.form.get('Physical_Activity_Level')),
            "Stress Level": float(request.form.get('Stress_Level')),
            "BMI Category": request.form.get('BMI_Category'),
            "Blood Pressure": request.form.get('Blood_Pressure'),
            "Heart Rate": float(request.form.get('Heart_Rate')),
            "Daily Steps": float(request.form.get('Daily_Steps'))
        }

        df = pd.DataFrame([data])

        # Encode categorical features
        for col in df.columns:
            if col in encoders:
                df[col] = df[col].apply(lambda x: x if x in encoders[col].classes_ else encoders[col].classes_[0])
                df[col] = encoders[col].transform(df[col])

        # Predict
        prediction = model.predict(df)[0]
        disorder_name = encoders['Sleep Disorder'].inverse_transform([prediction])[0]

        # Set color
        if disorder_name.lower() == 'insomnia':
            color = 'orange'
        elif disorder_name.lower() == 'sleep apnea':
            color = 'red'
        else:
            color = 'green'

        # Send input data back to HTML
        return render_template(
            'index.html',
            prediction_text=f"🩺 Predicted Sleep Disorder: {disorder_name}",
            color=color,
            form_data=data
        )

    except Exception as e:
        return render_template('index.html', prediction_text=f"⚠️ Error: {e}", color='blue', form_data=request.form)

if __name__ == "__main__":
    app.run(debug=True)
