import json

# --- Helper Functions ---

def load_card_database():
    """Loads the card database from the JSON file."""
    try:
        with open('data/cards.json', 'r', encoding='utf-8') as f:
            return json.load(f)
    except FileNotFoundError:
        print("FATAL ERROR: data/cards.json not found.")
        return {}

def _normalize_score(score, max_score):
    """Normalizes a score to a 0-100 scale."""
    if max_score == 0:
        return 0
    normalized = (score / max_score) * 100
    return min(max(normalized, 0), 100)

def _get_meta(card_data):
    """Helper to get labroyale_meta safely."""
    return card_data.get('labroyale_meta', {})

def _get_roles(card_data):
    """Helper to get roles dictionary."""
    return _get_meta(card_data).get('roles', {})

def _get_attributes(card_data):
    """Helper to get attributes dictionary."""
    return _get_meta(card_data).get('attributes', {})

# --- Scoring Logic Functions ---

def _calculate_attack_score(deck_cards_data):
    """Calculates the attack score based on 'win_condition' roles."""
    # Ambil skor win_condition tertinggi
    win_con_scores = sorted([_get_roles(card).get('win_condition', 0) for card in deck_cards_data], reverse=True)
    
    score = 0
    if win_con_scores:
        score += win_con_scores[0] # Skor penuh untuk win con utama
        if len(win_con_scores) > 1:
            score += win_con_scores[1] * 0.5 # Setengah skor untuk secondary/dual win con

    return _normalize_score(score, 100) # Max skor teoritis ~100-150

def _calculate_defense_score(deck_cards_data):
    """Calculates defense score based on roles and attributes."""
    ground_score = 0
    air_score = 0
    
    for card in deck_cards_data:
        roles = _get_roles(card)
        attrs = _get_attributes(card)
        targets = attrs.get('targets', [])
        
        # Base defensive value from specific roles
        def_value = (
            roles.get('tank_killer', 0) + 
            roles.get('swarm_clear', 0) + 
            roles.get('distraction', 0) +
            roles.get('control_reset', 0) +
            roles.get('control_position', 0) +
            roles.get('mini_tank', 0) +
            roles.get('tank', 0)
        )
        
        # Distribusikan skor berdasarkan target
        # Jika kartu bisa serang darat, tambahkan ke ground score
        if 'ground' in targets:
            ground_score += def_value
            # Bonus khusus untuk bangunan defensif
            if 'building_defensive' in attrs.get('card_type', ''):
                ground_score += 50 

        # Jika kartu bisa serang udara, tambahkan ke air score
        if 'air' in targets:
            air_score += def_value
            # Bonus untuk unit yang memang spesialis udara (biasanya support/ranged)
            if roles.get('support', 0) > 0:
                air_score += 20

    # Normalisasi (Angka pembagi ini estimasi, bisa di-tweak)
    normalized_ground = _normalize_score(ground_score, 400)
    normalized_air = _normalize_score(air_score, 300)
    
    total_score = (normalized_ground + normalized_air) / 2
    
    return {
        "total": total_score,
        "ground": normalized_ground,
        "air": normalized_air
    }

def _calculate_balance_score(deck_cards_data, average_elixir):
    """Calculates balance score based on attributes (spells) and elixir."""
    score = 0
    
    has_small_spell = False
    has_big_spell = False
    
    for card in deck_cards_data:
        roles = _get_roles(card)
        # Cek role spell secara langsung
        if roles.get('small_spell', 0) > 50:
            has_small_spell = True
        if roles.get('big_spell', 0) > 50:
            has_big_spell = True
    
    if has_small_spell: score += 25
    if has_big_spell: score += 25
    
    # Elixir Score (Ideal 3.0 - 4.0)
    if 3.0 <= average_elixir <= 4.0:
        score += 50
    elif 2.6 <= average_elixir < 3.0 or 4.0 < average_elixir <= 4.5:
        score += 30
    else:
        score += 10

    return _normalize_score(score, 100)

def _calculate_synergy_score(deck_cards_data):
    """Placeholder for synergy score."""
    return 75.0

# --- Main Public Analyzer Function ---

def analyze_deck(deck_card_names, card_db):
    if not deck_card_names or None in deck_card_names or len(deck_card_names) != 8:
        return None

    deck_cards_data = [card_db.get(name, {}) for name in deck_card_names]

    # Hitung rata-rata elixir menggunakan data root (api asli) atau attributes
    total_elixir = 0
    for card in deck_cards_data:
        # Coba ambil dari root dulu, kalau tidak ada coba dari attributes
        cost = card.get('elixirCost')
        if cost is None:
             # Mapping manual cost_class ke angka jika elixirCost hilang
             cost_class = _get_attributes(card).get('cost_class', 'medium')
             cost = {'cycle': 1, 'low': 3, 'medium': 5, 'high': 7}.get(cost_class, 4)
        total_elixir += cost

    average_elixir = total_elixir / 8.0 if total_elixir > 0 else 0

    defense_scores = _calculate_defense_score(deck_cards_data)
    attack_score = _calculate_attack_score(deck_cards_data)
    balance_score = _calculate_balance_score(deck_cards_data, average_elixir)
    synergy_score = _calculate_synergy_score(deck_cards_data)

    return {
        "average_elixir": round(average_elixir, 2),
        "scores": {
            "Attack": attack_score,
            "Defense": defense_scores['total'],
            "Balance": balance_score,
            "Synergy": synergy_score,
        },
        "sub_scores": {
            "defense_ground": defense_scores['ground'],
            "defense_air": defense_scores['air']
        }
    }