import hashlib
import json
import os
import time

FOLDER_TO_WATCH = "watched_files"
BASELINE_FILE = "baseline.json"

def get_file_hash(filepath):
    sha256 = hashlib.sha256()
    with open(filepath, "rb") as f:
        while chunk := f.read(4096):
            sha256.update(chunk)
    return sha256.hexdigest()
def create_baseline():
    hashes = {}
    for filename in os.listdir(FOLDER_TO_WATCH):
        filepath = os.path.join(FOLDER_TO_WATCH, filename)
        if os.path.isfile(filepath):
            hashes[filename] = get_file_hash(filepath)

    with open(BASELINE_FILE, "w") as f:
        json.dump(hashes, f, indent=4)
    print("Baseline created successfully!")

def monitor_files():
    with open(BASELINE_FILE, "r") as f:
        baseline = json.load(f)

    print("Monitoring started... Press Ctrl+C to stop.")
    while True:
        time.sleep(2)  # Check every 2 seconds
        current_files = {}

        for filename in os.listdir(FOLDER_TO_WATCH):
            filepath = os.path.join(FOLDER_TO_WATCH, filename)
            if os.path.isfile(filepath):
                current_hash = get_file_hash(filepath)
                current_files[filename] = current_hash

                # 1. Check for new files
                if filename not in baseline:
                    print(f"[ALERT] New file created: {filename}")
                # 2. Check for modified files
                elif baseline[filename] != current_hash:
                    print(f"[ALERT] File modified: {filename}")

        # 3. Check for deleted files
        for filename in baseline:
            if filename not in current_files:
                print(f"[ALERT] File deleted: {filename}")

        # Update baseline to current state so alerts don't repeat endlessly
        baseline = current_files
if __name__ == "__main__":
    print("1) Create new baseline")
    print("2) Start monitoring")
    choice = input("Choose an option (1 or 2): ")

    if choice == "1":
        create_baseline()
    elif choice == "2":
        if not os.path.exists(BASELINE_FILE):
            print("No baseline found! Run option 1 first.")
        else:
            monitor_files()
    else:
        print("Invalid choice.")
