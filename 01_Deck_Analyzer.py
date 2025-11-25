import streamlit as st
import plotly.graph_objects as go
from deck_analyzer import load_card_database, analyze_deck

# --- Konfigurasi Halaman ---
st.set_page_config(page_title="LabRoyale Deck Analyzer", layout="wide")

# --- Muat Data (dengan caching yang benar) ---
@st.cache_data
def load_data():
    """Memuat dan mengurutkan data kartu sekali saja."""
    card_db_data = load_card_database()
    all_card_names_data = sorted(list(card_db_data.keys()))
    return card_db_data, all_card_names_data

card_db, all_card_names = load_data()

# --- CSS Injection Minimalis ---
# Hanya untuk meratakan caption dari st.image bawaan.
st.markdown("""
<style>
    div[data-testid="stImage"] > figcaption {
        text-align: center;
    }
</style>
""", unsafe_allow_html=True)

# --- UI Aplikasi ---
st.title("LabRoyale Deck Analyzer")
st.markdown("---")

# --- Buat Dua Kolom Utama ---
col_left, col_right = st.columns([1, 1.1], gap="large")

# --- KOLOM KIRI (INPUT & PRATINJAU) ---
with col_left:
    st.subheader("Build Your Deck")
    
    selected_cards = [None] * 8
    
    input_row1 = st.columns(4)
    input_row2 = st.columns(4)
    all_input_cols = input_row1 + input_row2

    temp_selection = []
    for i, col in enumerate(all_input_cols):
        options_for_this_slot = ["Select a card..."] + [c for c in all_card_names if c not in temp_selection]
        
        with col:
            choice = st.selectbox(
                f"Card Slot {i+1}",
                options=options_for_this_slot,
                index=0,
                key=f"card_{i}",
                label_visibility="collapsed"
            )
            selected_cards[i] = choice
            if choice != "Select a card...":
                temp_selection.append(choice)

    processed_cards = [card if card != "Select a card..." else None for card in selected_cards]

    st.markdown("##### Deck Preview")
    preview_row1 = st.columns(4)
    preview_row2 = st.columns(4)
    all_preview_cols = preview_row1 + preview_row2

    for i, col in enumerate(all_preview_cols):
        card_name = processed_cards[i]
        with col:
            if card_name:
                # Cukup gunakan st.image. CSS akan menangani perataan caption.
                image_url = card_db[card_name]['iconUrls']['medium']
                st.image(image_url, caption=card_name)
            else:
                # Placeholder sederhana menggunakan container berborder.
                # Ini adalah cara paling andal untuk menjaga ruang tanpa "lompatan".
                container = st.container(height=230, border=True)

# --- KOLOM KANAN (ANALISIS REAL-TIME) ---
with col_right:
    st.subheader("Real-Time Analysis")
    
    unique_cards = {card for card in processed_cards if card is not None}
    
    if len(unique_cards) < sum(1 for card in processed_cards if card is not None):
        st.error("Duplicate cards detected. Please select 8 unique cards.")
    elif None in processed_cards:
        st.info("Select 8 unique cards to see the analysis.")
    else:
        results = analyze_deck(processed_cards, card_db)
        
        if results:
            st.metric(label="Average Elixir Cost", value=results['average_elixir'])
            
            scores = results['scores']
            categories = list(scores.keys())
            values = list(scores.values())
            fig = go.Figure()
            fig.add_trace(go.Scatterpolar(r=values, theta=categories, fill='toself', name='Deck Score'))
            fig.update_layout(
                polar=dict(radialaxis=dict(visible=True, range=[0, 100])),
                showlegend=False,
                margin=dict(l=40, r=40, t=40, b=40)
            )
            st.plotly_chart(fig, use_container_width=True)

            st.markdown("##### Detailed Analysis")
            sub_scores = results['sub_scores']
            ground_def = sub_scores['defense_ground']
            air_def = sub_scores['defense_air']
            
            st.write("Defense:")
            if ground_def > 75: st.success(f"Strong Ground Defense (Score: {ground_def:.0f})")
            elif ground_def > 50: st.info(f"Adequate Ground Defense (Score: {ground_def:.0f})")
            else: st.warning(f"Limited Ground Defense (Score: {ground_def:.0f})")

            if air_def > 75: st.success(f"Strong Air Defense (Score: {air_def:.0f})")
            elif air_def > 50: st.info(f"Adequate Air Defense (Score: {air_def:.0f})")
            else: st.error(f"Weak Air Defense (Score: {air_def:.0f})")