import os
import sys
import pickle
import numpy as np
import importlib.util
import random

# Define Paths
BASE_DIR = os.path.dirname(os.path.abspath(sys.argv[0]))
DATA_DIR = os.path.join(BASE_DIR, r"C:\Users\INDIA\Desktop\realworld_project\data")
MODEL_DIR = os.path.join(BASE_DIR, r"C:\Users\INDIA\Desktop\realworld_project\backend\models")
os.makedirs(DATA_DIR, exist_ok=True)
os.makedirs(MODEL_DIR, exist_ok=True)

# Ensure data folder is in Python's search path
sys.path.append(DATA_DIR)

# Dynamically load feature_extraction module
feature_extraction_path = os.path.join(DATA_DIR, "feature_extraction.py")
if os.path.exists(feature_extraction_path):
    spec = importlib.util.spec_from_file_location("feature_extraction", feature_extraction_path)
    feature_extraction = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(feature_extraction)
else:
    raise ImportError("feature_extraction.py not found in data/ directory")

def load_model():
    model_path = os.path.join(MODEL_DIR, "stacking_model.pkl")
    if not os.path.exists(model_path):
        raise FileNotFoundError(f"Model file not found: {model_path}")

    with open(model_path, "rb") as f:
        model = pickle.load(f)
    return model

def predict_url(url):
    model = load_model()
    features = feature_extraction.extract_features(url)
    prediction = model.predict(np.array(features).reshape(1, -1))
    result = "Legitimate" if prediction[0] == 1 else "Phishing"
    return result

if __name__ == "__main__":
    test_urls = [
        "https://www.google.com",
        "http://malicious-site.com",
        "https://secure-bank-login.com",
        "http://phishing-attack-site.org",
        "https://github.com",
        "http://fake-payment.com"
    ]
    
    for url in test_urls:
        print(f"URL: {url}, Prediction: {predict_url(url)}")
