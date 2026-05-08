import os
import sys
import pandas as pd
import numpy as np
from imblearn.over_sampling import SMOTE

# Ensure feature extraction script is accessible
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))  # Moves up one level
DATA_DIR = os.path.join(BASE_DIR, "data")
os.makedirs(DATA_DIR, exist_ok=True)

# Fix the import for feature_extraction.py
sys.path.append(DATA_DIR)  # Add 'data/' to sys.path
from feature_extraction import extract_features  # Now it will find the module

# Function to Load & Clean Data
def load_data(filename):
    filepath = os.path.join(DATA_DIR, filename)
    if os.path.exists(filepath):
        df = pd.read_csv(filepath, header=0)  # Ensure headers are read correctly
        df.dropna(inplace=True)  # Remove missing values
        df.columns = df.columns.str.lower()  # Standardize column names
        
        # Validate required columns
        if "url" not in df.columns or "label" not in df.columns:
            print(f"⚠️ Warning: {filename} does not contain 'url' or 'label' columns. Skipping.")
            return pd.DataFrame()

        df = df[df["url"].notnull()]  # Ensure URLs are valid
        print(f"✅ Loaded {filename}: {df.shape[0]} rows")
        return df
    else:
        print(f"⚠️ Warning: {filename} not found.")
        return pd.DataFrame()

# Load all CSV datasets
phishing_data = load_data("phishing_urls.csv")
legitimate_data = load_data("legitimate_urls.csv")
live_phishing_data = load_data("live_phishing_urls.csv")
live_legit_data = load_data("live_legit_urls.csv")

# Merge all datasets
all_data = pd.concat([phishing_data, legitimate_data, live_phishing_data, live_legit_data], ignore_index=True)
all_data.drop_duplicates(subset=["url", "label"], inplace=True)  # Remove duplicates

# Ensure 'url' and 'label' columns exist
if "url" not in all_data.columns or "label" not in all_data.columns:
    print("❌ Error: Missing 'url' or 'label' column in dataset.")
    sys.exit(1)

# Apply Feature Extraction (Convert URLs to numerical vectors)
try:
    extracted_features = all_data["url"].apply(extract_features)
    X = np.array(extracted_features.tolist())  # Extract features
    y = all_data["label"].values  # Labels (Phishing = 0, Legitimate = 1)
except Exception as e:
    print(f"❌ Error in feature extraction: {e}")
    sys.exit(1)

# ✅ Final Data Distribution Check
legit_count = sum(y == 1)
phish_count = sum(y == 0)

print(f"📊 Data Distribution Before Balancing: Legitimate={legit_count}, Phishing={phish_count}")

# ✅ Apply SMOTE only if needed
if legit_count < phish_count:
    print("⚠️ Warning: Not enough legitimate URLs. Applying SMOTE for balance.")
    smote = SMOTE(sampling_strategy=1.0, random_state=42)  # Make legitimate count = phishing count
    X_resampled, y_resampled = smote.fit_resample(X, y)
else:
    X_resampled, y_resampled = X, y

# Handle URL assignment after SMOTE
real_url_count = len(all_data)  # Original dataset size
synthetic_count = len(y_resampled) - real_url_count  # Number of synthetic samples created by SMOTE

# Copy existing URLs and append placeholders for synthetic samples
url_column = list(all_data["url"].values) + ["synthetic_url_" + str(i) for i in range(synthetic_count)]

# Convert to DataFrame
feature_columns = [f"feature_{i}" for i in range(X_resampled.shape[1])]
balanced_data = pd.DataFrame(X_resampled, columns=feature_columns)

# Assign URLs (real + synthetic)
balanced_data.insert(0, "url", url_column[:len(balanced_data)])  # Ensures exact match
balanced_data["label"] = y_resampled

# Save Cleaned & Balanced Data
output_file = os.path.join(DATA_DIR, "clean_combined_urls.csv")
balanced_data.to_csv(output_file, index=False)

print(f" Data processing complete! Final dataset saved as `{output_file}`.")