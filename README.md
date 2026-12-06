# Mini-Project-Bola

Prediksi hasil pertandingan FIFA World Cup menggunakan Machine Learning, dilengkapi analisis korelasi ekonomi negara (GDP per capita) terhadap performa tim.

Mini-project untuk trial class / webinar 2 jam — topik AI & Data Science untuk pemula.

---

## Datasets

### 1. International Football Results (1872–2024)
**Sumber:** [Kaggle — martj42](https://www.kaggle.com/datasets/martj42/international-football-results-from-1872-to-2017)

Dataset utama berisi hasil pertandingan sepak bola internasional dari tahun 1872 sampai sekarang (~45.000+ pertandingan). Dari dataset ini kita filter hanya pertandingan **FIFA World Cup**.

File yang dipakai:
| File | Keterangan |
|---|---|
| `results.csv` | Data utama — tanggal, tim home/away, skor, jenis turnamen, lokasi |
| `former_names.csv` | Mapping nama negara yang sudah berganti nama (misal: tidak dipakai langsung di pipeline saat ini, tersedia sebagai referensi) |
| `goalscorers.csv` | Detail pencetak gol per pertandingan (tidak dipakai di pipeline utama) |
| `shootouts.csv` | Hasil adu penalti (tidak dipakai di pipeline utama) |

### 2. GDP per Capita (current US$)
**Sumber:** [World Bank](https://data.worldbank.org/indicator/NY.GDP.PCAP.CD)

Data pendapatan rata-rata per kapita tiap negara dari tahun 1960–2025. Dipakai untuk menjawab pertanyaan: **apakah negara yang lebih kaya cenderung lebih sering menang di World Cup?**

File yang dipakai:
| File | Keterangan |
|---|---|
| `gdp_per_capita.csv` | Data GDP per capita tiap negara per tahun (format World Bank, 4 baris header) |
| `gdp_country_metadata.csv` | Info tambahan per negara: region, income group — berguna untuk mapping nama negara |

---

## Struktur Project

```
Mini-Project-Bola/
├── data/
│   ├── raw/                        # Dataset asli dari Kaggle & World Bank, tidak diubah
│   └── processed/                  # Data hasil cleaning, siap dipakai EDA & modeling
│       ├── wc_clean.csv            # Data World Cup bersih + fitur hasil feature engineering
│       └── win_rate_per_team.csv   # Win rate historis tiap tim
├── notebooks/
│   ├── 01_data_understanding.ipynb # Eksplorasi awal: cek shape, kolom, missing values
│   ├── 02_data_cleaning.ipynb      # Filter World Cup, buat target W/D/L, feature engineering
│   ├── 03_eda.ipynb                # Visualisasi & analisis korelasi (win rate, GDP, dst)
│   ├── 04_modeling.ipynb           # Train & evaluasi Logistic Regression + Random Forest
│   └── 05_coba_prediksi.ipynb      # Coba model secara interaktif (input nama tim, lihat hasil + alasan)
├── models/
│   └── model.pkl                   # Model terbaik (otomatis terpilih berdasar akurasi) siap dipakai app
├── app/
│   ├── app.py                       # Entry point — router (st.navigation)
│   ├── style.py                     # Shared visual system (CSS + chart theme)
│   └── pages/
│       ├── prediksi.py              # Halaman prediksi
│       └── dashboard_insight.py     # Halaman dashboard insight
├── requirements.txt                # Daftar dependency Python
├── README.md                       # Dokumentasi project (file ini)
└── CLAUDE.md                       # Panduan kerja untuk Claude Code di repo ini (di-gitignore)
```

---

## Tech Stack

- Python, Pandas, NumPy, Matplotlib, Seaborn
- Scikit-learn (Logistic Regression, Random Forest)
- Streamlit (deployment)

---

## Alur Project

1. **Data Understanding** — eksplorasi dataset awal
2. **Data Cleaning** — filter, missing values, feature engineering
3. **EDA** — visualisasi & analisis korelasi GDP vs win rate
4. **Modeling** — train Logistic Regression & Random Forest, evaluasi model, simpan model dengan akurasi tertinggi
5. **Coba Prediksi** — input nama tim secara interaktif, lihat hasil prediksi + alasan
6. **Streamlit App** — deploy prediksi interaktif

---

## Cara Menjalankan

### 1. Install dependency

```bash
pip install -r requirements.txt
```

### 2. Jalankan notebook (opsional — untuk lihat proses data cleaning, EDA, training model)

```bash
jupyter notebook
```

Urutan: `01_data_understanding` → `02_data_cleaning` → `03_eda` → `04_modeling` → `05_coba_prediksi`.

### 3. Jalankan Streamlit app

```bash
streamlit run app/app.py
```

Buka `http://localhost:8501` di browser. App punya 2 halaman (pilih lewat sidebar):
- **Prediksi** — pilih Tim A vs Tim B, lihat prediksi hasil W/D/L + probabilitas
- **Dashboard Insight** — EDA interaktif: distribusi hasil, top win rate, tren gol, home advantage, GDP vs win rate, korelasi antar faktor

Model (`models/model.pkl`) sudah tersedia di repo, jadi app bisa langsung dijalankan tanpa perlu training ulang.

### Google Colab

Tiap notebook (`01`–`05`) sudah punya cell setup otomatis untuk Colab — tidak perlu install apapun manual.

1. Buka [Google Colab](https://colab.research.google.com)
2. **File → Open notebook → GitHub**
3. Masukkan repo: `vnymyz/worldcup-win-predicition`
4. Pilih notebook yang ingin dibuka (misal `01_data_understanding.ipynb`)
5. Jalankan **cell pertama** (Setup Colab) — ini otomatis clone seluruh repo dan pindah ke folder kerja yang benar
6. Lanjut jalankan cell-cell berikutnya seperti biasa

**Untuk pindah ke notebook lain** (02, 03, 04, 05):
- Ulangi **File → Open notebook → GitHub**
- Masukkan repo yang sama: `vnymyz/worldcup-win-predicition`
- Pilih notebook yang ingin dibuka — akan terbuka di tab baru
- Jalankan lagi cell pertama (Setup Colab) — karena repo sudah pernah di-clone sebelumnya, proses ini jadi lebih cepat (langsung skip clone, cukup pindah folder kerja)

> Catatan: **Streamlit app** (`app/app.py`) tidak dijalankan di Colab — Colab tidak bisa serve web app secara langsung. Jalankan Streamlit app secara lokal di laptop untuk demo.
