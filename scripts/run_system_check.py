import requests
import json
import sys

def main():
    url = "http://127.0.0.1:8000/system-check"
    try:
        r = requests.get(url, timeout=30)
        r.raise_for_status()
        data = r.json()
        with open("system-check.json", "w", encoding="utf-8") as f:
            json.dump(data, f, indent=2)
        print("Wrote system-check.json")
    except Exception as e:
        print("Failed to fetch system-check:", e)
        sys.exit(1)

if __name__ == "__main__":
    main()
