import requests
import pandas as pd
import os
import io  # Import io for StringIO

# Define data directory
DATA_DIR =r"C:\Users\INDIA\Desktop\realworld_project\data"
os.makedirs(DATA_DIR, exist_ok=True)

# Fallback file path
FALLBACK_LEGIT_FILE = os.path.join(DATA_DIR, "legitimate_urls_only (1).csv")

def fetch_live_phishing_urls():
    try:
        # OpenPhish URL feed
        openphish_url = "https://openphish.com/feed.txt"
        response = requests.get(openphish_url, timeout=10)
        phishing_urls = response.text.strip().split("\n")

        # PhishTank feed (direct CSV file)
        phishtank_url = "https://data.phishtank.com/data/online-valid.csv"
        phishtank_response = requests.get(phishtank_url, timeout=10)
        phishtank_urls = []

        if phishtank_response.status_code == 200:
            phishtank_data = pd.read_csv(io.StringIO(phishtank_response.text))  # Corrected method
            if "url" in phishtank_data.columns:
                phishtank_urls = phishtank_data["url"].tolist()

        # Combine both sources and remove duplicates
        all_phishing_urls = list(set(phishing_urls + phishtank_urls))

        # **Limit to the top 5000 phishing URLs**
        all_phishing_urls = all_phishing_urls[:5000] if len(all_phishing_urls) > 5000 else all_phishing_urls

        # Save to CSV
        df = pd.DataFrame(all_phishing_urls, columns=["url"])
        df["label"] = 0  # Label 0 for phishing
        df.to_csv(os.path.join(DATA_DIR, "live_phishing_urls.csv"), index=False)

        print(f"✔ Live phishing URLs updated successfully. ({len(all_phishing_urls)} URLs)")
        return len(all_phishing_urls)  # Return phishing count for balancing

    except Exception as e:
        print(f"❌ Error fetching phishing URLs: {e}")
        return 0

def fetch_live_legit_urls(phishing_count):
    try:
        legit_urls = set()  # Using a set to ensure uniqueness

        # **1️⃣ Fetch from Tranco Top 1M Sites**
        try:
            tranco_url = "https://tranco-list.eu/top-1m.csv"
            response = requests.get(tranco_url, timeout=10)
            if response.status_code == 200:
                df = pd.read_csv(io.StringIO(response.text), names=["rank", "domain"])
                legit_urls.update(["https://" + domain for domain in df["domain"].tolist()])
                print(f"✔ Fetched {len(df)} domains from Tranco Top 1M")
        except Exception as e:
            print(f"❌ Error fetching Tranco domains: {e}")

        # **2️⃣ Fetch from Cisco Umbrella Popular Domains**
        try:
            umbrella_url = "http://s3-us-west-1.amazonaws.com/umbrella-static/top-1m.csv.zip"
            response = requests.get(umbrella_url, timeout=10)
            if response.status_code == 200:
                zip_df = pd.read_csv(io.BytesIO(response.content), compression="zip", names=["rank", "domain"])
                legit_urls.update(["https://" + domain for domain in zip_df["domain"].tolist()])
                print(f"✔ Fetched {len(zip_df)} domains from Cisco Umbrella")
        except Exception as e:
            print(f"❌ Error fetching Cisco Umbrella domains: {e}")

        # **3️⃣ Use fallback predefined legitimate sites**
        fallback_legit = [
            "https://www.google.com", "https://www.facebook.com",
            "https://www.amazon.com", "https://www.microsoft.com",
            "https://www.apple.com", "https://www.wikipedia.org",
            "https://www.netflix.com", "https://www.yahoo.com",
            "https://www.bing.com", "https://www.ebay.com"
        ]
        legit_urls.update(fallback_legit)  # Add unique fallback sites

        # **Check if the number of legitimate URLs is enough**
        if len(legit_urls) < phishing_count:
            print(f"⚠️ Not enough live legitimate URLs fetched. Using local fallback file: {FALLBACK_LEGIT_FILE}")
            try:
                fallback_df = pd.read_csv(FALLBACK_LEGIT_FILE)
                fallback_legit_urls = fallback_df["url"].tolist()
                legit_urls.update(fallback_legit_urls)  # Add unique fallback sites
            except Exception as e:
                print(f"❌ Error loading fallback legitimate URLs file: {e}")

        # **Ensure legitimate URLs match phishing count (5000)**
        legit_urls = list(legit_urls)

        # **Trim to exact match with phishing count**
        legit_urls = legit_urls[:phishing_count] if len(legit_urls) > phishing_count else legit_urls

        # Save to CSV
        df_legit = pd.DataFrame(legit_urls, columns=["url"])
        df_legit["label"] = 1  # Label 1 for legitimate
        df_legit.to_csv(os.path.join(DATA_DIR, "live_legit_urls.csv"), index=False)

        print(f"✔ Live legitimate URLs updated successfully. ({len(legit_urls)} URLs)")

    except Exception as e:
        print(f"❌ Error fetching legitimate URLs: {e}")

def update_live_data():
    phishing_count = fetch_live_phishing_urls()  # Get phishing count
    if phishing_count > 0:
        fetch_live_legit_urls(phishing_count)  # Match legitimate URLs count (5000)

    print("✅ Live data update complete.")

if __name__ == "__main__":
    update_live_data()
