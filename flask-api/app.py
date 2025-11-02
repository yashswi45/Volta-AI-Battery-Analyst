import numpy as np
import pickle
import pandas as pd
from flask import Flask, request, jsonify
from flask_cors import CORS
from tensorflow.keras.models import load_model

app = Flask(__name__)
CORS(app)

try:
    model = load_model('battery_model.h5')
    scaler = pickle.load(open('scaler.pkl', 'rb'))
    print("--- Model and scaler loaded successfully ---")
except Exception as e:
    print(f"--- Error loading model or scaler: {e} ---")
    model = None
    scaler = None


@app.route('/predict', methods=['POST'])
def predict():
    if not model or not scaler:
        return jsonify({'error': 'Model or scaler not loaded'}), 500

    try:
        data = request.get_json(force=True)
        raw_sequence = data['sequence']
        df_sequence = pd.DataFrame(raw_sequence, columns=['SoH', 'RUL'])
        scaled_sequence = scaler.transform(df_sequence)
        reshaped_sequence = np.reshape(scaled_sequence, (1, 10, 2))
        scaled_prediction = model.predict(reshaped_sequence)
        prediction = scaler.inverse_transform(scaled_prediction)

        # --- THIS IS THE FIX ---
        # We convert the numpy 'float32' to a standard Python 'float'
        response = {
            'predicted_soh': float(prediction[0][0]),
            'predicted_rul': float(prediction[0][1])
        }
        # ---------------------

        return jsonify(response)

    except Exception as e:
        print(f"--- ERROR DURING PREDICTION: {str(e)} ---")
        return jsonify({'error': str(e)}), 400


if __name__ == '__main__':
    app.run(debug=True, port=5000)

