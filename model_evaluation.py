import sys
import os
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))
PROJECT_PATH = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


import pickle
import numpy as np
from sklearn.metrics import accuracy_score, classification_report, confusion_matrix
from data.feature_extraction import extract_features
import pandas as pd

def load_model():
    with open(r"C:\Users\INDIA\Desktop\realworld_project\backend\models\stacking_model.pkl", "rb") as f:
        model = pickle.load(f)
    return model

def evaluate_model():
    # Load test dataset
 
    test_data = pd.read_csv(os.path.join(PROJECT_PATH, r"C:\Users\INDIA\Desktop\realworld_project\data", "datacombined_dataset.csv"))

    X_test = np.array([extract_features(url) for url in test_data["url"]])
    y_test = test_data["label"].values
    
    # Load trained model
    model = load_model()
    y_pred = model.predict(X_test)
    
    # Compute metrics
    accuracy = accuracy_score(y_test, y_pred)
    report = classification_report(y_test, y_pred)
    conf_matrix = confusion_matrix(y_test, y_pred)
    
    # Save evaluation results
    with open("backend/performance_metrics.txt", "w") as f:
        f.write(f"Accuracy: {accuracy * 100:.2f}%\n\n")
        f.write("Classification Report:\n")
        f.write(report)
        f.write("\nConfusion Matrix:\n")
        f.write(str(conf_matrix))
    
    print(f"Model Evaluation Completed - Accuracy: {accuracy * 100:.2f}%")

if __name__ == "__main__":
    evaluate_model()
