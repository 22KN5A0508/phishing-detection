import os
import sys
import pandas as pd
import numpy as np
import pickle
from sklearn.model_selection import train_test_split
from sklearn.ensemble import GradientBoostingClassifier, RandomForestClassifier, StackingClassifier
from sklearn.svm import SVC
from xgboost import XGBClassifier
from sklearn.metrics import accuracy_score, precision_score, recall_score, f1_score, classification_report
from imblearn.over_sampling import SMOTE

# ✅ Fix: Correct Data Directory Path
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))  # Move one level up
DATA_DIR = os.path.join(BASE_DIR, "data")  # Correct path to `data/`
BACKEND_DIR = os.path.join(BASE_DIR, "backend")
MODEL_PATH = os.path.join(BACKEND_DIR, "models", "stacking_model.pkl")
METRICS_PATH = os.path.join(BACKEND_DIR, "models", "performance_metrics.txt")

os.makedirs(DATA_DIR, exist_ok=True)
os.makedirs(os.path.dirname(MODEL_PATH), exist_ok=True)

# ✅ Fix: Import `feature_extraction.py` Correctly
sys.path.append(DATA_DIR)
from feature_extraction import extract_features  # Ensure feature extraction module is accessible

def load_data():
    # ✅ Load the clean combined dataset instead of four separate datasets
    processed_data_path = os.path.join(DATA_DIR, "clean_combined_urls.csv")
    if os.path.exists(processed_data_path):
        all_data = pd.read_csv(processed_data_path)
        print(f"✅ Loaded cleaned combined dataset: {all_data.shape[0]} rows")
    else:
        raise FileNotFoundError(f"❌ Error: {processed_data_path} not found. Ensure preprocessing has been run.")
    
    # Ensure necessary columns exist
    if "url" not in all_data.columns or "label" not in all_data.columns:
        raise ValueError("❌ Error: 'url' or 'label' column is missing in dataset.")
    
    X = np.array(all_data["url"].apply(extract_features).tolist())  # Extract features
    y = all_data["label"].values  # Labels (Phishing = 0, Legitimate = 1)
    
    return X, y

def train_and_save_model():
    X, y = load_data()
    print(f"Feature shape before training: {X.shape}")  # Debugging feature shape
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.3, stratify=y, random_state=42)

    base_models = [
        ("gradient_boosting", GradientBoostingClassifier(n_estimators=150, learning_rate=0.1, max_depth=4)),
        ("svm", SVC(probability=True, kernel='rbf', C=0.5, gamma=0.05)),  
        ("random_forest", RandomForestClassifier(n_estimators=150, max_depth=8))  
    ]

    stacking_model = StackingClassifier(estimators=base_models, final_estimator=XGBClassifier(n_estimators=150, learning_rate=0.1, max_depth=4))
    stacking_model.fit(X_train, y_train)

    y_pred = stacking_model.predict(X_test)

    accuracy = accuracy_score(y_test, y_pred)
    precision = precision_score(y_test, y_pred, average='weighted', zero_division=1)
    recall = recall_score(y_test, y_pred, average='weighted', zero_division=1)
    f1 = f1_score(y_test, y_pred, average='weighted')

    # ✅ Save Model
    with open(MODEL_PATH, "wb") as f:
        pickle.dump(stacking_model, f)

    # ✅ Save Performance Metrics
    with open(METRICS_PATH, "w") as f:
        f.write(f"Accuracy: {accuracy}\n")
        f.write(f"Precision: {precision}\n")
        f.write(f"Recall: {recall}\n")
        f.write(f"F1-Score: {f1}\n")
        f.write("\nClassification Report:\n")
        f.write(classification_report(y_test, y_pred))

    print(f"✅ Model trained successfully with accuracy: {accuracy}, precision: {precision}, recall: {recall}, f1-score: {f1}")
    print(f"✔ Performance metrics saved at: {METRICS_PATH}")

if __name__ == "__main__":
    train_and_save_model()