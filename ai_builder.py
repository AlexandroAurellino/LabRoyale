import streamlit as st
from gensim.models import Word2Vec
import itertools
import numpy as np

# --- Constants ---
MODEL_PATH = "models/card2vec_v2.model"
CARDS_DB_PATH = "data/cards.json"
CBR_DATASET_PATH = "data/all_decks_with_duplicates.json"

# --- Helper Functions ---

def _get_meta(card_data):
    if not isinstance(card_data, dict): return {}
    return card_data.get('labroyale_meta', {})

def _get_roles(card_data):
    return _get_meta(card_data).get('roles', {})

def _get_attributes(card_data):
    return _get_meta(card_data).get('attributes', {})

# --- Asset Loading ---
@st.cache_resource
def load_ai_assets():
    try:
        model = Word2Vec.load(MODEL_PATH)
    except FileNotFoundError:
        model = None
    
    try:
        import json
        with open(CARDS_DB_PATH, 'r', encoding='utf-8') as f:
            card_db = json.load(f)
    except FileNotFoundError:
        card_db = None
        
    try:
        import json
        with open(CBR_DATASET_PATH, 'r', encoding='utf-8') as f:
            cbr_dataset = json.load(f)
    except FileNotFoundError:
        cbr_dataset = None
        
    return model, card_db, cbr_dataset

# --- CBR & AI Logic ---

def identify_outlier_card(model, core_cards):
    if not model or len(core_cards) < 3: return None
    similarity_scores = {}
    for card in core_cards:
        other_cards = [c for c in core_cards if c != card]
        scores = []
        for other in other_cards:
            try:
                scores.append(model.wv.similarity(card, other))
            except: scores.append(0)
        similarity_scores[card] = sum(scores) / len(scores) if scores else 0
    if similarity_scores:
        return min(similarity_scores, key=similarity_scores.get)
    return None

def run_cbr_analysis(core_cards, cbr_dataset, model=None):
    if not core_cards or not cbr_dataset:
        return {}, "No core cards."
    
    core_set = set(core_cards)
    matches = [d for d in cbr_dataset if core_set.issubset(set(d))]
    status = f"Found {len(matches)} exact matches."

    if not matches and len(core_cards) >= 3 and model:
        outlier = identify_outlier_card(model, core_cards)
        if outlier:
            smart_subset = [c for c in core_cards if c != outlier]
            matches = [d for d in cbr_dataset if set(smart_subset).issubset(set(d))]
            if matches: status = f"Relaxed: Dropped '{outlier}', found {len(matches)} matches."

    if not matches and len(core_cards) > 1:
        for subset in itertools.combinations(core_cards, len(core_cards) - 1):
            matches.extend([d for d in cbr_dataset if set(subset).issubset(set(d))])
        if matches: status = f"Relaxed: Found {len(matches)} partial matches."

    if not matches: return {}, "No matches found."

    freq = {}
    for deck in matches:
        for card in deck:
            if card not in core_set:
                freq[card] = freq.get(card, 0) + 1
    
    return {k: v / len(matches) for k, v in freq.items()}, status

def get_ai_scores(model, core_cards):
    if not model or not core_cards: return {}
    try:
        return dict(model.wv.most_similar(positive=core_cards, topn=100))
    except: return {}

def combine_and_rank(cbr_scores, ai_scores, cbr_w=0.7, ai_w=0.3):
    all_cards = set(cbr_scores.keys()) | set(ai_scores.keys())
    combined = []
    for c in all_cards:
        score = (cbr_w * cbr_scores.get(c, 0)) + (ai_w * ai_scores.get(c, 0))
        combined.append((c, score))
    return sorted(combined, key=lambda x: x[1], reverse=True)

# --- Rules & Categorization (UPDATED FOR NEW TAXONOMY) ---

def apply_deck_rules(ranked_candidates, deck_so_far, card_db):
    deck_data = [card_db.get(c, {}) for c in deck_so_far]
    
    # Rule checks using ATTRIBUTES and ROLES
    has_champion = any(_get_roles(c).get('champion', 0) > 0 for c in deck_data)
    
    # Hitung bangunan tipe 'defensive' atau 'spawner' (bukan siege/wincon)
    def_buildings = 0
    for c in deck_data:
        ctype = _get_attributes(c).get('card_type', '')
        if 'building_defensive' in ctype or 'building_spawner' in ctype:
            def_buildings += 1
    
    final_candidates = []
    for card_name, score in ranked_candidates:
        if card_name in deck_so_far: continue
        
        c_data = card_db.get(card_name, {})
        roles = _get_roles(c_data)
        attrs = _get_attributes(c_data)
        final_score = score

        # Penalty: Max 1 Champion
        if roles.get('champion', 0) > 0 and has_champion:
            final_score -= 2.0

        # Penalty: Max 1 Defensive Building (biasanya)
        ctype = attrs.get('card_type', '')
        if 'building_defensive' in ctype or 'building_spawner' in ctype:
            if def_buildings >= 1:
                final_score -= 0.5 # Penalti sedang untuk bangunan kedua
            if def_buildings >= 2:
                final_score -= 2.0 # Penalti berat untuk bangunan ketiga

        final_candidates.append((card_name, final_score))

    return sorted(final_candidates, key=lambda x: x[1], reverse=True)

def detect_archetype(core_cards, card_db):
    # Logika sederhana berbasis trigger card (Win Conditions)
    has = lambda cards: any(c in core_cards for c in cards)
    
    if has(["Golem", "Lava Hound", "Electro Giant", "Giant", "Goblin Giant"]):
        return "Beatdown", "Build big pushes behind your tank."
    if has(["X-Bow", "Mortar"]):
        return "Siege", "Defend your building and lock onto tower."
    if has(["Goblin Barrel", "Skeleton Barrel", "Princess"]):
        return "Log Bait", "Bait spells and punish."
    if has(["Hog Rider", "Miner", "Wall Breakers", "Balloon"]):
        return "Cycle / Chip", "Out-cycle counters and chip damage."
    if has(["Three Musketeers", "Royal Hogs"]):
        return "Split Lane", "Attack both lanes to split defense."
    
    return "Control / Balanced", "Positive elixir trades and counter-push."

def categorize_recommendations(recommendations, card_db, deck_so_far):
    """
    Mengelompokkan rekomendasi berdasarkan ROLE SPESIFIK dari cards.json.
    Tidak ada penyederhanaan/penggabungan kategori yang mengubah makna.
    Multi-label: Satu kartu bisa masuk ke beberapa kategori jika memenuhi syarat.
    """
    # Definisi Kategori sesuai Taxonomy Roles
    categories = {
        "Win Conditions": [],
        "Tank Killers (High DPS)": [],      # Role: tank_killer
        "Swarm Clear (Splash)": [],         # Role: swarm_clear
        "Defensive Tanks & Distraction": [], # Roles: tank, mini_tank, distraction
        "Control (Reset & Position)": [],   # Roles: control_reset, control_position
        "Bridge Spam & Pressure": [],       # Role: bridge_spam
        "Spells": [],                       # Type: spell
        "Buildings": [],                    # Type: building
        "Versatile Support": []             # Role: support (Jika tidak masuk kategori spesifik lain)
    }

    for card_name, score in recommendations:
        if score < 0.10: continue 

        c_data = card_db.get(card_name, {})
        roles = _get_roles(c_data)
        attrs = _get_attributes(c_data)
        ctype = attrs.get('card_type', '')
        
        is_assigned_specific = False # Penanda jika sudah masuk kategori spesifik (non-support)

        # 1. Win Conditions
        if roles.get('win_condition', 0) > 80:
            categories["Win Conditions"].append((card_name, score))
            is_assigned_specific = True
        
        # 2. Spells (Berdasarkan Tipe Kartu)
        if 'spell' in ctype:
            categories["Spells"].append((card_name, score))
            is_assigned_specific = True
            
        # 3. Buildings (Berdasarkan Tipe Kartu)
        if 'building' in ctype:
            categories["Buildings"].append((card_name, score))
            is_assigned_specific = True
            
        # 4. Tank Killers (Role Spesifik)
        # Menangkap kartu seperti Mini PEKKA, Inferno Dragon, Hunter
        if roles.get('tank_killer', 0) > 70:
            categories["Tank Killers (High DPS)"].append((card_name, score))
            is_assigned_specific = True

        # 5. Swarm Clear (Role Spesifik)
        # Menangkap kartu seperti Valkyrie, Wizard, Baby Dragon
        if roles.get('swarm_clear', 0) > 70:
            categories["Swarm Clear (Splash)"].append((card_name, score))
            is_assigned_specific = True

        # 6. Defensive Tanks (Role Spesifik)
        # Menangkap Knight, Ice Golem, Guards
        if roles.get('mini_tank', 0) > 75 or roles.get('tank', 0) > 80 or roles.get('distraction', 0) > 80:
            categories["Defensive Tanks & Distraction"].append((card_name, score))
            is_assigned_specific = True

        # 7. Control (Role Spesifik)
        # Menangkap Tornado, Zap, Electro Wizard
        if roles.get('control_reset', 0) > 75 or roles.get('control_position', 0) > 75:
            categories["Control (Reset & Position)"].append((card_name, score))
            is_assigned_specific = True

        # 8. Bridge Spam (Role Spesifik)
        # Menangkap Bandit, Royal Ghost, Battle Ram
        if roles.get('bridge_spam', 0) > 75:
            categories["Bridge Spam & Pressure"].append((card_name, score))
            is_assigned_specific = True

        # 9. Versatile Support (Fallback)
        # Hanya jika kartu punya role support tinggi TAPI belum masuk kategori spesifik "Killer/Splash/Control"
        # Atau jika kita ingin menampilkan support murni (seperti Mother Witch)
        if roles.get('support', 0) > 75:
            categories["Versatile Support"].append((card_name, score))

    return categories

def generate_recommendations(model, card_db, cbr_dataset, core_cards, top_n=8):
    cbr_scores, status = run_cbr_analysis(core_cards, cbr_dataset, model)
    ai_scores = get_ai_scores(model, core_cards)
    
    if cbr_scores:
        hybrid = combine_and_rank(cbr_scores, ai_scores)
        final = apply_deck_rules(hybrid, core_cards, card_db)
        return final[:top_n], status
    elif ai_scores:
        ai_list = sorted(ai_scores.items(), key=lambda x: x[1], reverse=True)
        final = apply_deck_rules(ai_list, core_cards, card_db)
        return final[:top_n], "CBR failed. Using Pure AI."
        
    return [], "No recommendations."