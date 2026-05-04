import requests, os
from dotenv import load_dotenv
load_dotenv()
def google_safe_browsing_check(url):
    api_key = os.getenv("GOOGLE_API_KEY")
    endpoint = f"https://safebrowsing.googleapis.com/v4/threatMatches:find?key={api_key}"
    payload = {
        "client": {"clientId": "phishing-detector", "clientVersion": "1.0"},
        "threatInfo": {"threatTypes": ["MALWARE","SOCIAL_ENGINEERING"],
                       "platformTypes": ["ANY_PLATFORM"],
                       "threatEntryTypes": ["URL"],
                       "threatEntries": [{"url": url}]}
    }
    response = requests.post(endpoint, json=payload)
    return "malicious" if response.json().get("matches") else "safe"
