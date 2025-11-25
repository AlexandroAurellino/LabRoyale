import sys
import os

# Trik untuk menambahkan direktori utama ke path agar kita bisa mengimpor clash_api
# Ini memungkinkan kita menjalankan skrip dari dalam folder /scripts
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from clash_api import get_top_players_tags

def main():
    """
    Menjalankan tes koneksi sederhana ke Clash Royale API.
    """
    print("="*60)
    print("   Starting Clash Royale API Connection Test...")
    print("="*60)
    print("\nAttempting to fetch the top 5 players from the global leaderboard...")

    # Kita hanya meminta 5 pemain untuk tes yang cepat
    top_players = get_top_players_tags(limit=5)

    print("\n--- TEST RESULTS ---")

    if top_players:
        print("\n✅ SUCCESS: Connection to the Clash Royale API was successful!")
        print("Your API key is valid and your current IP address is authorized.")
        print("\nTop 5 Player Tags Fetched:")
        for i, tag in enumerate(top_players):
            print(f"  {i+1}: {tag}")
        print("\nYou can now proceed with running 'collect_deck_data.py'.")
    else:
        print("\n❌ FAILED: Could not connect to the Clash Royale API.")
        print("The detailed error message should be printed above (in the 'DEBUG INFO' block).")
        print("Please check the 'reason' and 'message' in the response.")
        print("The most common issue is 'accessDenied.invalidIp'. If you see this,")
        print("you need to update the IP address in your Clash Royale Developer Portal key settings.")

    print("\n" + "="*60)
    print("   Test complete.")
    print("="*60)


if __name__ == "__main__":
    main()