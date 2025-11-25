import streamlit as st
from ai_builder import load_ai_assets, run_cbr_analysis, get_ai_scores, combine_and_rank, apply_deck_rules

st.set_page_config(page_title="AI Engine Test", layout="wide")
st.title("Full AI Engine Pipeline Analysis")

# --- Muat Aset ---
model, card_db, cbr_dataset = load_ai_assets()

if card_db and cbr_dataset and model:
    all_card_names = sorted(list(card_db.keys()))
    st.markdown("---")
    
    st.info("Select 2 to 4 core cards to analyze the recommendation pipeline.")
    selected_cards = st.multiselect(
        "Select your core cards:",
        options=all_card_names,
        placeholder="Choose cards..."
    )
    
    if selected_cards:
        # --- Jalankan seluruh pipeline AI langkah demi langkah ---
        # Langkah 1: CBR (dengan relaksasi kendala)
        cbr_scores_dict, status_message = run_cbr_analysis(selected_cards, cbr_dataset)
        
        # Langkah 2: AI Murni
        ai_scores_dict = get_ai_scores(model, selected_cards)
        
        # Langkah 3: Hibrida (Gabungan)
        hybrid_recs = combine_and_rank(cbr_scores_dict, ai_scores_dict)
        
        # Langkah 4: Final (dengan Aturan)
        final_recs = apply_deck_rules(hybrid_recs, selected_cards, card_db)
        
        # Siapkan data untuk ditampilkan
        cbr_pure_recs = sorted(cbr_scores_dict.items(), key=lambda item: item[1], reverse=True)

        # Tampilkan pesan status dari engine CBR
        st.caption(f"CBR Engine Status: {status_message}")
        st.markdown("---")
        
        # Buat 3 kolom untuk perbandingan
        col1, col2, col3 = st.columns(3)

        with col1:
            st.subheader("1. Pure CBR Output")
            # Tampilkan caption dinamis berdasarkan status
            if "exact matches" in status_message:
                st.caption("Based on exact popularity search.")
            elif "partial matches" in status_message:
                st.caption("Based on relaxed (partial) search.")
            else:
                st.caption("Popularity search.")
            if cbr_pure_recs:
                for card_name, score in cbr_pure_recs[:8]:
                    st.progress(score, text=f"**{card_name}** ({score:.0%})")
            else:
                st.warning("CBR found no matches.")

        with col2:
            st.subheader("2. Hybrid (CBR + AI)")
            st.caption("Popularity influenced by AI synergy.")
            if hybrid_recs:
                for card_name, score in hybrid_recs[:8]:
                    st.progress(min(score, 1.0), text=f"**{card_name}** ({score:.2f})")
            else:
                # Ini akan terjadi jika CBR dan AI keduanya gagal
                st.warning("Hybrid engine produced no results.")
                
        with col3:
            st.subheader("3. Final (AI + Rules)")
            st.caption("Hybrid score refined by deck-building rules.")
            if final_recs:
                for card_name, score in final_recs[:8]:
                    # Visualisasikan skor dengan warna untuk menyoroti perubahan
                    if score < 0:
                        st.error(f"**{card_name}** (Final Score: {score:.2f})")
                    else:
                        st.success(f"**{card_name}** (Final Score: {score:.2f})")
            else:
                st.warning("No final recommendations after applying rules.")

else:
    st.error("Could not load AI assets. Check console for errors.")