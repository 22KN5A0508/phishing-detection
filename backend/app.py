import os
import sys
import threading
import pickle
import numpy as np
import re
from flask import Flask, request, jsonify
from flask_cors import CORS  # Ensure cross-origin access

# Define paths correctly
BASE_DIR = os.path.dirname(os.path.abspath(__file__))  # Points to backend/
PROJECT_DIR = os.path.dirname(BASE_DIR)  # Moves up one level (realworld_project/)
DATA_DIR = os.path.join(PROJECT_DIR, "data")  # Points to data/ outside backend
MODEL_DIR = os.path.join(BASE_DIR, "models")  # Points to backend/models

MODEL_PATH = os.path.join(MODEL_DIR, "stacking_model.pkl")
FEATURE_EXTRACTION_PATH = os.path.join(DATA_DIR, "feature_extraction.py")

# Ensure directories exist
os.makedirs(DATA_DIR, exist_ok=True)
os.makedirs(MODEL_DIR, exist_ok=True)

# Load Feature Extraction Module
import importlib.util

if os.path.exists(FEATURE_EXTRACTION_PATH):
    spec = importlib.util.spec_from_file_location("feature_extraction", FEATURE_EXTRACTION_PATH)
    feature_extraction = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(feature_extraction)
else:
    raise FileNotFoundError("Feature extraction module missing: data/feature_extraction.py")

# Ensure extract_features function exists
if not hasattr(feature_extraction, "extract_features"):
    raise AttributeError("Feature extraction module does not have 'extract_features' function.")

# Load trained stacking model
if os.path.exists(MODEL_PATH):
    with open(MODEL_PATH, "rb") as f:
        model = pickle.load(f)
else:
    raise FileNotFoundError("Trained model file missing: models/stacking_model.pkl")

app = Flask(__name__)
CORS(app)  # Enable cross-origin access

def is_valid_url(url):
    """Checks if the given URL is valid."""
    regex = re.compile(
        r'^(?:http|https):\/\/'  # Require http or https
        r'(?:[a-zA-Z0-9-]+\.)+[a-zA-Z]{2,6}'  # Domain name
        r'(?:\/\S*)?$'  # Optional path
    )
    return re.match(regex, url) is not None

@app.route("/predict", methods=["POST"])
def predict():
    """Predicts if a URL is Phishing, Legitimate, or Invalid"""
    data = request.get_json()
    url = data.get("url")

    if not url:
        return jsonify({"error": "No URL provided"}), 400

    if not is_valid_url(url):
        return jsonify({"url": url, "prediction": "Invalid"}), 200

    # Extract features from the URL
    features = feature_extraction.extract_features(url)
    
    if features is None:
        return jsonify({"url": url, "prediction": "Invalid"}), 200

    # Ensure features are properly structured
    feature_dict = {
        "URL Length": features[0],
        "Dot Count": features[1],
        "Hyphen Count": features[2],
        "Special Characters": features[3],
        "Contains IP": features[4],
        "Domain Length": features[5],
        "TLD Length": features[6],
        "Subdomain Count": features[7],
        "Digit Count": features[8],
        "Contains HTTPS": features[9],
        "Contains HTTP (no HTTPS)": features[10],
        "Shannon Entropy": features[11],
        "Redirection Found": features[12],
        "Shortened URL": features[13],
        "Contains @ Symbol": features[14],
        "Port Number Present": features[15],
        "HTTPS in Domain": features[16],
        "Favicon Indicator": features[17],
        "Phishing Keywords Count": features[18],
        "Request URL Indicator": features[19],
        "Anchor Indicator": features[20],
        "Script & Link Heuristic": features[21],
        "SFH (Server Form Handling)": features[22],
        "Mailto Presence": features[23],
        "iFrame Presence": features[24],
        "Digit Ratio in Domain": features[25],
        "Sensitive Words in Subdomain": features[26],
        "Path Length": features[27],
        "Slash Count": features[28],
        "Equal Sign Count": features[29],
    }

    # Convert feature list to NumPy array for model prediction
    features_array = np.array(features).reshape(1, -1)

    # Make prediction
    prediction = model.predict(features_array)
    result = "Legitimate" if prediction[0] == 1 else "Phishing"

    return jsonify({"url": url, "prediction": result, "features": feature_dict})

@app.route("/status", methods=["GET"])
def status():
    """Checks if API is running"""
    return jsonify({"status": "API is running"})

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True, threaded=True)


