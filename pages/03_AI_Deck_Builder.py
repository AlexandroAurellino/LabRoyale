import streamlit as st
from ai_builder import load_ai_assets, generate_recommendations, detect_archetype, categorize_recommendations
from deck_analyzer import load_card_database

# --- Konfigurasi Halaman ---
st.set_page_config(page_title="AI Deck Builder", layout="wide")

# --- Muat Aset ---
model, card_db, cbr_dataset = load_ai_assets()
all_card_names = sorted(list(card_db.keys()))

# --- CSS untuk Tampilan ---
st.markdown("""
<style>
    div[data-testid="stImage"] > figcaption { text-align: center; font-size: 0.8rem; }
    .archetype-box {
        padding: 1rem;
        background-color: rgba(255, 255, 255, 0.05);
        border-left: 5px solid #4CAF50;
        border-radius: 5px;
        margin-bottom: 1rem;
    }
    .rec-category-header {
        margin-top: 1rem;
        border-bottom: 1px solid rgba(255, 255, 255, 0.2);
        padding-bottom: 0.5rem;
    }
</style>
""", unsafe_allow_html=True)

st.title("🤖 AI Deck Builder & Strategist")
st.caption("Build professional decks with AI-powered synergy analysis and archetype detection.")
st.markdown("---")

col_left, col_right = st.columns([1, 1.8], gap="large")

# ==========================
# KOLOM KIRI: KARTU INTI
# ==========================
with col_left:
    st.subheader("1. Your Core")
    st.info("Select 1-5 cards to define your strategy.")
    
    selected_core_cards = st.multiselect(
        "Select Cards",
        options=all_card_names,
        placeholder="e.g., Golem, X-Bow, Hog Rider...",
        label_visibility="collapsed"
    )

    if selected_core_cards:
        st.markdown("##### Selected:")
        # Tampilkan kartu inti (Grid kecil)
        cols = st.columns(4)
        for i, card_name in enumerate(selected_core_cards):
            with cols[i % 4]:
                image_url = card_db[card_name]['iconUrls']['medium']
                st.image(image_url, caption=card_name, use_container_width=True)

# ==========================
# KOLOM KANAN: ANALISIS & REKOMENDASI
# ==========================
with col_right:
    if not selected_core_cards:
        st.markdown(
            """
            <div style='text-align: center; padding: 50px; color: gray;'>
                <h3>👈 Start by selecting cards on the left</h3>
                <p>The AI will detect your strategy and suggest the perfect support cards.</p>
            </div>
            """, unsafe_allow_html=True
        )
    
    else:
        # 1. DETEKSI ARCHETYPE
        archetype_name, archetype_desc = detect_archetype(selected_core_cards, card_db)
        
        st.subheader("2. Strategy Analysis")
        st.markdown(f"""
        <div class="archetype-box">
            <h3 style="margin-top:0;">🏹 Archetype: {archetype_name}</h3>
            <p>{archetype_desc}</p>
        </div>
        """, unsafe_allow_html=True)

        # 2. GENERATE REKOMENDASI
        st.subheader("3. Smart Recommendations (Ordered by Need)")
        
        if len(selected_core_cards) >= 8:
             st.success("Your deck is full! Head over to the **Deck Analyzer** to grade it.")
        else:
            # Minta kandidat lebih banyak (40) karena threshold sudah diturunkan
            raw_recommendations, status_msg = generate_recommendations(
                model, card_db, cbr_dataset, selected_core_cards, top_n=40
            )
            
            if raw_recommendations:
                grouped_recs = categorize_recommendations(raw_recommendations, card_db, selected_core_cards)
                
                # --- LOGIKA DINAMIS BARU ---
                # 1. Filter kategori yang kosong
                # 2. Hitung skor maksimum di setiap kategori untuk pengurutan
                categories_to_display = []
                
                for category, cards in grouped_recs.items():
                    # Filter kartu yang sudah ada di dek
                    valid_cards = [c for c in cards if c[0] not in selected_core_cards]
                    
                    if valid_cards:
                        # Ambil skor tertinggi di kategori ini
                        top_score = max(score for name, score in valid_cards)
                        # Simpan: (Nama Kategori, List Kartu Valid, Skor Tertinggi)
                        categories_to_display.append((category, valid_cards, top_score))
                
                # 3. Urutkan kategori berdasarkan Skor Tertinggi (Descending)
                # Kategori dengan kartu yang paling "dibutuhkan" (skor tinggi) akan muncul paling atas
                categories_to_display.sort(key=lambda x: x[2], reverse=True)
                
                # --- TAMPILKAN HASIL ---
                if categories_to_display:
                    for category, valid_cards, top_score in categories_to_display:
                        # Header kategori
                        st.markdown(f"<h5 style='border-bottom: 1px solid #444; padding-bottom: 5px; margin-top: 20px; color: #4CAF50;'>{category}</h5>", unsafe_allow_html=True)
                        
                        # Tampilkan max 4 kartu terbaik per kategori
                        cols = st.columns(4)
                        for i, (card_name, score) in enumerate(valid_cards[:4]):
                            with cols[i]:
                                image_url = card_db[card_name]['iconUrls']['medium']
                                st.image(image_url, use_container_width=True)
                                st.caption(f"**{card_name}**\nScore: {score:.2f}")
                else:
                     st.warning("No specific recommendations found after filtering. Try adding different core cards.")
            else:
                st.warning("Could not generate recommendations. Try adjusting your core cards.")