import sys
import os
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))
import json
import time
from clash_api import get_top_players_tags, get_player_battle_log

# --- Constants ---
NUM_PLAYERS_TO_FETCH = 1000
OUTPUT_FILE_PATH = 'data/all_decks_with_duplicates.json' # Ganti nama file output
API_CALL_DELAY_SECONDS = 0.1

def main():
    print(f"Starting data collection for top {NUM_PLAYERS_TO_FETCH} players...")
    player_tags = get_top_players_tags(limit=NUM_PLAYERS_TO_FETCH)
    if not player_tags:
        print("\nFailed to get top player tags. Aborting.")
        return

    print(f"Successfully fetched {len(player_tags)} player tags.")
    
    all_decks = [] # MENGGUNAKAN LIST, BUKAN SET
    
    for i, tag in enumerate(player_tags):
        print(f"Processing player {i+1}/{len(player_tags)} ({tag})...")
        battle_log = get_player_battle_log(tag)
        if not battle_log:
            print(f"  -> No battle log retrieved for {tag}. Skipping.")
            continue
            
        decks_found_for_player = 0
        for battle in battle_log:
            if battle.get('type') not in ['PvP', 'pathOfLegend']:
                continue
            try:
                deck_cards = battle['team'][0]['cards']
                if len(deck_cards) == 8:
                    deck_list = sorted([card['name'] for card in deck_cards])
                    all_decks.append(deck_list) # Langsung tambahkan ke list
                    decks_found_for_player += 1
            except (KeyError, IndexError, TypeError):
                continue

        if decks_found_for_player > 0:
            print(f"  -> Found {decks_found_for_player} decks. Total decks collected so far: {len(all_decks)}")

        time.sleep(API_CALL_DELAY_SECONDS) 

    print(f"\nData collection complete. Collected a total of {len(all_decks)} decks (including duplicates).")
    
    decks_to_save = all_decks
    
    try:
        with open(OUTPUT_FILE_PATH, 'w', encoding='utf-8') as f:
            json.dump(decks_to_save, f, indent=2)
        print(f"Successfully saved all decks to {OUTPUT_FILE_PATH}.")
    except IOError as e:
        print(f"Error saving data to file: {e}")

if __name__ == "__main__":
    main()