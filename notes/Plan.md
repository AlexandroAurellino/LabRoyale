# Rencana Proyek: LabRoyale

## 1. Nama Proyek

**LabRoyale**

Nama ini dipilih untuk mencerminkan fungsi inti aplikasi sebagai "laboratorium" bagi para pemain Clash Royale, di mana mereka dapat menganalisis, bereksperimen, dan merancang dek dengan bantuan data dan kecerdasan buatan.

## 2. Visi & Misi Proyek

- **Visi:** Menjadi alat bantu (companion app) berbasis web yang paling cerdas dan intuitif bagi para pemain Clash Royale di semua tingkatan, membantu mereka memahami dinamika permainan dan membangun dek yang lebih baik.
- **Misi:** Mengembangkan aplikasi Streamlit yang memanfaatkan data live dari Clash Royale API dan model AI untuk menyediakan fitur analisis dek mendalam, sistem penilaian yang komprehensif, dan rekomendasi dek generatif yang personal.

## 3. Fitur Utama (Core Features)

### 3.1. Sistem Penilaian Dek (Deck Scoring System)

Sistem ini akan menganalisis 8 kartu yang dimasukkan pengguna dan memberikan skor kuantitatif berdasarkan empat pilar, yang divisualisasikan menggunakan Radar Chart.

- **Serangan:** Mengukur potensi dek untuk menghancurkan menara, berdasarkan keberadaan _win condition_ dan kartu pendukung kerusakan tinggi.
- **Pertahanan:** Mengukur kemampuan dek untuk bertahan dari serangan, berdasarkan keberadaan bangunan pertahanan, _tank killer_, dan kartu kontrol gerombolan (_splash_).
- **Sinergi:** Mengukur seberapa baik kartu-kartu dalam dek bekerja bersama, dihitung menggunakan Matriks Sinergi internal.
- **Keseimbangan:** Menganalisis keserbagunaan dek, termasuk rata-rata biaya Elixir dan kelengkapan peran-peran kunci (mantra kecil/besar, anti-udara).

### 3.2. Pembangun Dek AI Generatif (AI Generative Deck Builder)

Fitur inti yang memungkinkan pengguna berkolaborasi dengan AI untuk membuat dek baru. Fitur ini menggunakan **Model Hibrida dengan Prioritas Statis**.

- **Model Statis (Strategi Utama):**

  - Sebuah model AI (misalnya, _Card2Vec_ berbasis Word2Vec) yang telah dilatih secara offline pada puluhan ribu dek pemain top.
  - Memberikan rekomendasi kartu berikutnya secara **instan** berdasarkan sinergi matematis yang mendalam.
  - Menjadi andalan utama yang menjamin aplikasi tidak akan pernah gagal memberikan rekomendasi.

- **Analisis Dinamis (Alat Bantu Kontekstual):**
  - Setelah rekomendasi statis ditampilkan, aplikasi akan memanggil API secara _live_.
  - Mencari dek dari pemain top yang menggunakan kombinasi kartu yang sama.
  - Jika data ditemukan, akan ditampilkan rekomendasi tambahan dengan label "Sedang Tren di Meta Saat Ini".

### 3.3. Analisis Mendalam: Kontra & Sinergi

Memberikan wawasan kualitatif di luar angka skor.

- **Analisis Kelemahan (Counters):** Mengidentifikasi titik lemah dek (misalnya, pertahanan udara yang buruk) dan menampilkan kartu atau arketipe dek yang menjadi ancaman terbesar.
- **Analisis Kekuatan (Synergies):** Menyoroti 2-3 kombo kartu paling kuat di dalam dek pengguna dan memberikan tips singkat tentang cara menggunakannya.

## 4. Fondasi Sistem: Basis Pengetahuan Kartu

Ini adalah komponen backend yang paling krusial. Sebuah file `cards.json` yang akan berisi "tag" untuk setiap kartu di dalam game.

- **Struktur Data:** Setiap kartu akan memiliki atribut seperti:
  - **Dasar:** `nama`, `elixir`, `tipe`.
  - **Fungsional:** `target`, `damage_type`.
  - **Peran (Tags):** `win_condition`, `tank_killer`, `splash_ground`, `small_spell`, `cycle_card`, dll.
  - **Meta:** `sinergi_kuat_dengan`, `dikontra_oleh`.
- **Sumber Kebenaran:** Database ini akan menjadi referensi utama untuk semua logika Sistem Penilaian dan Analisis Mendalam.

## 5. Desain Antarmuka & Pengalaman Pengguna (UI/UX)

Aplikasi akan dirancang untuk menjadi bersih, cepat, dan intuitif menggunakan komponen Streamlit.

- **Halaman Utama:** Sambutan singkat dengan dua tombol aksi utama: "Analisis Dek Saya" dan "Buatkan Saya Dek Baru".
- **Alur Analisis:**
  1.  Pengguna memilih 8 kartu melalui `st.selectbox`.
  2.  Hasil ditampilkan dalam dua kolom (`st.columns`):
      - **Kiri:** Daftar kartu, rata-rata elixir, kurva elixir.
      - **Kanan:** Radar Chart skor, diikuti oleh analisis teks untuk Kontra dan Sinergi.
- **Alur AI Builder:**
  1.  Pengguna memilih kartu inti via `st.multiselect`.
  2.  Rekomendasi dari Model Statis muncul seketika.
  3.  Pengguna memilih salah satu rekomendasi untuk ditambahkan ke dek.
  4.  Indikator loading muncul saat Analisis Dinamis berjalan, dan hasilnya ditampilkan sebagai informasi tambahan jika tersedia.

## 6. Arsitektur Teknis

- **Framework:** Python & Streamlit.
- **Manajemen Data:**
  - Database kartu disimpan dalam file `data/cards.json`.
  - Model AI yang telah dilatih disimpan dalam file `models/card2vec.model`.
- **Interaksi API:**
  - Semua fungsi API akan diisolasi dalam `clash_api.py`.
  - Kunci API akan disimpan dengan aman menggunakan `st.secrets`.
  - Caching (`@st.cache_data` & `@st.cache_resource`) akan digunakan secara ekstensif untuk mempercepat waktu muat dan mengurangi panggilan API yang tidak perlu.
- **Struktur Proyek:** Kode akan dipecah menjadi modul-modul logis (`app.py`, `deck_analyzer.py`, `ai_builder.py`, dll.) untuk keterbacaan dan pemeliharaan yang lebih baik.
- **Deployment:** Aplikasi akan di-deploy menggunakan Streamlit Community Cloud untuk kemudahan dan aksesibilitas.

## 7. Rencana Pengembangan (Roadmap)

Proyek akan dipecah menjadi beberapa fase untuk memastikan pengembangan yang terkelola.

- **Fase 1: Fondasi & MVP (Minimum Viable Product)**

  1.  Membangun versi awal **Basis Pengetahuan Kartu** (`cards.json`) untuk 30-40 kartu paling populer.
  2.  Mengimplementasikan **Sistem Penilaian Dek** beserta visualisasi Radar Chart.
  3.  Membangun UI dasar untuk alur "Analisis Dek".
  4.  _Tujuan: Meluncurkan versi fungsional dari fitur analisis._

- **Fase 2: Integrasi Kecerdasan Buatan**

  1.  Mengumpulkan data dek dari API untuk pelatihan.
  2.  Melatih dan menyimpan **Model Statis (Card2Vec)**.
  3.  Membangun UI interaktif untuk **Pembangun Dek AI**, mengintegrasikan model statis.
  4.  _Tujuan: Meluncurkan fitur AI Builder yang menjadi nilai jual utama._

- **Fase 3: Fitur Lanjutan & Penyempurnaan**

  1.  Mengimplementasikan **Analisis Dinamis** sebagai fitur tambahan pada AI Builder.
  2.  Membangun logika untuk analisis **Kontra & Sinergi** secara detail.
  3.  Menyempurnakan UI/UX berdasarkan umpan balik awal.
  4.  Melengkapi `cards.json` untuk semua kartu di dalam game.

- **Fase 4: Pemeliharaan & Iterasi Berkelanjutan**
  1.  Membuat skrip untuk otomatisasi pengumpulan data dan pelatihan ulang model secara berkala (misalnya, setiap 2 minggu).
  2.  Memperbarui `cards.json` setiap kali ada perubahan keseimbangan (balance changes) atau kartu baru.

---
