# konfigurasi.py
import os

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
NAMA_DB = 'perpustakaan.db'
DB_PATH = os.path.join(BASE_DIR, NAMA_DB)
KATEGORI_BUKU = ["Fiksi", "Non-Fiksi", "Sains", "Sejarah", "Teknologi", "Biografi", "Anak-anak", "Lainnya"]
DENDA_PER_HARI = 1000.0 # Denda per hari dalam Rupiah