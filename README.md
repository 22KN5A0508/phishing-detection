# Phishing Detection Project

## Overview
This project is designed to detect phishing URLs using a **Stacking Model (SVM + Logistic Regression)**. 
It includes data preprocessing, feature extraction, model training, and a browser extension for real-time URL checking.

## Features
- **Dataset Cleaning & Preprocessing**
- **Feature Extraction from URLs**
- **Stacking Model Training (SVM + Logistic Regression)**
- **Model Evaluation with Accuracy & Confusion Matrix**
- **Browser Extension for Real-Time Phishing Detection**
- **Jupyter Notebook for Training & Visualization**

## Installation & Setup

### 1. Install Required Dependencies
Run the following command in your terminal or command prompt:
```bash
pip install -r backend/requirements.txt
```

### 2. Preprocess Data
Ensure the dataset is in the `/data/` folder and run:
```bash
python backend/data_preprocessing.py
```

### 3. Train the Model
Use the Jupyter Notebook (`model_training.ipynb`) to train and evaluate the model step by step.

### 4. Run the Backend Server
Start the Flask API to serve predictions:
```bash
python backend/app.py
```

### 5. Load the Chrome Extension
1. Open `chrome://extensions/` in Google Chrome.
2. Enable **Developer Mode** (top right corner).
3. Click **"Load Unpacked"** and select the `extension/` folder.
4. Click on the extension icon and enter a URL to check if it is phishing or legitimate.

## Notes
- Ensure the dataset is updated regularly for the best accuracy.
- Modify `backend/config.py` to adjust settings like API endpoints or model parameters.
- The extension connects to `http://127.0.0.1:5000/predict`, so make sure the backend is running.

---

## Author: AI-Enhanced Humanized Development

Enjoy using this phishing detection system! 🚀
