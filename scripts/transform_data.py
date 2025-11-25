import json

def enrich_api_data_for_labroyale(api_data):
    """
    Mengubah format array API menjadi format objek LabRoyale,
    menggabungkan 'items' dan 'supportItems', menjaga semua data asli,
    dan menambahkan placeholder kita.
    """
    labroyale_db = {}
    
    # Daftar kunci yang berisi data kartu yang bisa dimainkan
    card_lists_keys = ['items', 'supportItems']
    
    for key in card_lists_keys:
        if key not in api_data:
            print(f"Warning: Key '{key}' not found in the JSON file. Skipping.")
            continue
            
        for card in api_data[key]:
            card_name = card['name']
            
            # Salin semua data asli dari kartu tersebut
            new_card_data = card.copy()
            
            # Tambahkan object baru kita untuk data LabRoyale
            new_card_data["labroyale_meta"] = {
                "notes": "Placeholder for LabRoyale specific metadata",
                "weighted_roles": {}
            }
            
            # Simpan dengan nama sebagai kunci
            labroyale_db[card_name] = new_card_data
            
    return labroyale_db

def main():
    """
    Main function to read, transform, and save the data.
    """
    input_file = 'data/new_cards_from_api.json'
    output_file = 'data/cards.json'
    
    print(f"Reading raw data from {input_file}...")
    try:
        with open(input_file, 'r', encoding='utf-8') as f:
            api_data = json.load(f)
    except FileNotFoundError:
        print(f"Error: File {input_file} not found. Please save the API JSON file there.")
        return
    except json.JSONDecodeError:
        print(f"Error: Failed to parse {input_file}. Ensure it's valid JSON.")
        return
        
    print("Data read successfully. Starting transformation and enrichment...")
    new_database = enrich_api_data_for_labroyale(api_data)
    
    if new_database:
        print("Transformation successful. Saving to new format in data/cards.json...")
        # Sort by card name for readability
        sorted_database = dict(sorted(new_database.items()))
        
        with open(output_file, 'w', encoding='utf-8') as f:
            json.dump(sorted_database, f, indent=2, ensure_ascii=False)
            
        print("\nSuccess! The file data/cards.json has been created with the correct format.")
        print(f"Processed a total of {len(sorted_database)} cards.")
        print("\nNext Step: We are ready to begin the gradual enrichment of the data.")
    else:
        print("Failed to transform data.")

if __name__ == "__main__":
    main()