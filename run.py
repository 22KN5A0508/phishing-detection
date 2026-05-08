import subprocess

def start_flask_server():
    print("Starting Flask API...")
    subprocess.Popen(["python", "backend/app.py"])

def main():
    start_flask_server()
    print("Flask API is running. Open the Chrome extension to start testing.")

if __name__ == "__main__":
    main()