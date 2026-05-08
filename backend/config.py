import os

# Configuration settings for paths and API keys

# Paths for datasets
DATA_PATH = "data/"
PHISHING_DATA = os.path.join(DATA_PATH, "phishing_urls.csv")
LEGITIMATE_DATA = os.path.join(DATA_PATH, "legitimate_urls.csv")
LIVE_PHISHING_DATA = os.path.join(DATA_PATH, "live_phishing_urls.csv")
LIVE_LEGITIMATE_DATA = os.path.join(DATA_PATH, "live_legit_urls.csv")


# Paths for models
MODEL_PATH = "models/"
STACKING_MODEL = os.path.join(MODEL_PATH, "stacking_model.pkl")
SVM_MODEL = os.path.join(MODEL_PATH, "svm_model.pkl")
RANDOM_FOREST_MODEL = os.path.join(MODEL_PATH, "randomforest_model.pkl")

# API keys (if needed for external services like PhishTank, VirusTotal, etc.)
PHISHTANK_API_KEY = "your_phishtank_api_key"
GOOGLE_SAFE_BROWSING_API_KEY = "your_google_safe_browsing_api_key"

# Flask server settings
FLASK_HOST = "0.0.0.0"
FLASK_PORT = 5000

# Logging settings
LOG_FILE = "backend/debug.log"
