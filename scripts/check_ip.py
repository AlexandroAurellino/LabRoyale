# check_my_ip.py
import requests

def get_my_public_ip():
    try:
        response = requests.get('https://api.ipify.org?format=json')
        return response.json()['ip']
    except:
        return "Unable to fetch IP"

if __name__ == "__main__":
    ip = get_my_public_ip()
    print(f"Your current public IP: {ip}")
    print(f"Add this IP to: https://developer.clashroyale.com/")