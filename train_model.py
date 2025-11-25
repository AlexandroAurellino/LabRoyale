import json
import logging
import os
from gensim.models import Word2Vec

# --- Konfigurasi Logging ---
logging.basicConfig(
    format='%(asctime)s - %(levelname)s - %(message)s',
    level=logging.INFO
)

# --- Constants ---
DATA_FILE = 'data/all_decks_with_duplicates.json'
MODEL_FILE = 'models/card2vec_v2.model'
VECTOR_SIZE = 128 #  Jumlah dimensi vektor (bisa diubah)
WINDOW_SIZE = 5   # Jarak maksimum antara kata yang diprediksi dan kata saat ini
MIN_COUNT = 2     # Abaikan kata dengan frekuensi di bawah ini

def load_deck_data(file_path):
    """Memuat data dek dari file JSON."""
    try:
        with open(file_path, 'r') as f:
            return json.load(f)
    except FileNotFoundError:
        logging.error(f"File not found: {file_path}")
        return None
    except json.JSONDecodeError:
        logging.error(f"Error decoding JSON from {file_path}")
        return None

def train_word2vec_model(decks, vector_size=128, window=5, min_count=2):
    """Melatih model Word2Vec pada data dek."""
    if not decks:
        logging.warning("No deck data to train on. Returning None.")
        return None

    # Pelatihan model Word2Vec
    try:
        model = Word2Vec(
            sentences=decks,
            vector_size=vector_size,
            window=window,
            min_count=min_count,
            workers=4 # Menggunakan beberapa core CPU untuk mempercepat pelatihan
        )
        return model
    except Exception as e:
        logging.error(f"An error occurred during model training: {e}")
        return None

def save_word2vec_model(model, file_path):
    """Menyimpan model Word2Vec ke dalam file."""
    if model:
        try:
            # Buat folder models jika belum ada
            os.makedirs(os.path.dirname(file_path), exist_ok=True)
            model.save(file_path)
            logging.info(f"Model saved to {file_path}")
        except Exception as e:
            logging.error(f"An error occurred saving the model: {e}")
    else:
        logging.warning("No model to save. Returning")

def main():
    """
    Fungsi utama untuk melakukan pelatihan model.
    """
    # 1. Muat data dek
    logging.info(f"Loading deck data from: {DATA_FILE}")
    decks = load_deck_data(DATA_FILE)
    if not decks:
        logging.error("Failed to load deck data. Exiting.")
        return

    # 2. Pelatihan model Word2Vec
    logging.info("Training Word2Vec model...")
    model = train_word2vec_model(decks, vector_size=VECTOR_SIZE, window=WINDOW_SIZE, min_count=MIN_COUNT)

    # 3. Simpan model
    save_word2vec_model(model, MODEL_FILE)

if __name__ == "__main__":
    main()