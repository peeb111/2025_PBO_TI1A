# setup_db_perpustakaan.py
import sqlite3
import os
from konfigurasi import DB_PATH # Ambil path dari konfigurasi

def setup_database():
    print(f"Memeriksa/membuat database di: {DB_PATH}")
    conn = None
    try:
        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()
        sql_create_table = """
        CREATE TABLE IF NOT EXISTS peminjaman (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            judul_buku TEXT NOT NULL,
            peminjam TEXT NOT NULL,
            kategori TEXT,
            tanggal_pinjam DATE NOT NULL,
            tanggal_kembali_seharusnya DATE NOT NULL,
            tanggal_kembali_aktual DATE,
            denda REAL DEFAULT 0.0
        );"""
        print(" Membuat tabel 'peminjaman' (jika belum ada)...")
        cursor.execute(sql_create_table)
        conn.commit()
        print(" -> Tabel 'peminjaman' siap.")
        return True
    except sqlite3.Error as e:
        print(f" -> Error SQLite saat setup: {e}")
        return False
    finally:
        if conn:
            conn.close()
            print(" -> Koneksi DB setup ditutup.")

if __name__ == "__main__":
    print("--- Memulai Setup Database Perpustakaan ---")
    if setup_database():
        print(f"\nSetup database '{os.path.basename(DB_PATH)}' selesai.")
    else:
        print(f"\nSetup database GAGAL.")
    print("--- Setup Database Selesai ---")