import requests
import toml
import os
import json
import re

# --- Impor yang Benar untuk Menonaktifkan Peringatan SSL ---
import urllib3
try:
    urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)
except AttributeError:
    # Penanganan untuk versi urllib3 yang lebih lama jika diperlukan
    print("Warning: Could not disable InsecureRequestWarning.")
    pass

# --- Constants ---
BASE_URL = "https://api.clashroyale.com/v1"

# --- Helper Function for Loading API Key ---
def _load_api_key():
    secrets_path = os.path.join(os.getcwd(), ".streamlit", "secrets.toml")
    # ... (sisa fungsi ini tidak berubah) ...
    try:
        with open(secrets_path, "r") as f:
            secrets = toml.load(f)
        return secrets.get("CLASH_ROYALE_API_KEY")
    except (FileNotFoundError, KeyError):
        return None

# --- Main Initialization ---
API_KEY = _load_api_key()

if not API_KEY:
    print("FATAL ERROR: Could not retrieve API Key.")

# --- Public API Functions ---
def get_top_players_tags(limit=1000):
    if not API_KEY: return None
    
    headers = {"Authorization": f"Bearer {API_KEY}"}
    endpoint = f"{BASE_URL}/locations/global/pathoflegend/players"
    params = {"limit": limit}
    
    print("\n[NETWORK DEBUG] Attempting to make request with the following parameters:")
    print(f"  - URL: {endpoint}")
    print(f"  - Timeout: 15 seconds")
    print(f"  - SSL Verify: False")

    try:
        response = requests.get(endpoint, headers=headers, params=params, timeout=15, verify=False)
        response.raise_for_status()
        print("[NETWORK DEBUG] Request successful. Status code: 200")
        data = response.json()
        return [player['tag'] for player in data.get('items', [])]

    except requests.exceptions.Timeout:
        print("\n[!] NETWORK ERROR: The request timed out.")
        print("This means a connection was attempted but the server did not respond in time.")
        print("Possible causes: Slow internet, or a firewall is blocking/slowing the connection.")
        return None
    except requests.exceptions.ConnectionError as e:
        print(f"\n[!] NETWORK ERROR: A connection error occurred.")
        print("This is a low-level network issue, often due to a firewall or DNS problem.")
        print(f"Detailed error: {e}")
        return None
    except requests.exceptions.HTTPError as e:
        _handle_http_error(e)
        return None
    except requests.exceptions.RequestException as e:
        print(f"\n[!] AN UNEXPECTED REQUESTS ERROR OCCURRED: {e}")
        return None

def get_player_battle_log(player_tag):
    if not API_KEY: return None
    headers = {"Authorization": f"Bearer {API_KEY}"}
    safe_player_tag = player_tag.replace('#', '%23')
    endpoint = f"{BASE_URL}/players/{safe_player_tag}/battlelog"
    try:
        response = requests.get(endpoint, headers=headers, timeout=10, verify=False)
        response.raise_for_status()
        return response.json()
    except requests.exceptions.RequestException:
        return None

def _handle_http_error(e):
    # ... (sisa fungsi ini tidak berubah) ...
    print("\n" + "="*25 + " API DEBUG INFO " + "="*25)
    print(f"AN HTTP ERROR OCCURRED: {e}")
    print(f"Status Code: {e.response.status_code}")
    print("\nRAW RESPONSE BODY FROM API:")
    try:
        error_json = e.response.json()
        print(json.dumps(error_json, indent=2))
        reason = error_json.get("reason", "")
        message = error_json.get("message", "")
        if "invalidIp" in reason:
            ip_match = re.search(r'(\d{1,3}\.\d{1,3}\.\d{1,3}\.\d{1,3})', message)
            if ip_match:
                print("\n" + "-"*15 + " DETECTED IP ADDRESS " + "-"*15)
                print(f"   >>>   {ip_match.group(1)}   <<<")
                print("\n   ACTION: Copy this IP address and add it to your key in the developer portal.")
                print("-"*(51))
    except json.JSONDecodeError:
        print(e.response.text)
    print("="*64 + "\n")