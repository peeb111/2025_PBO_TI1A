# manajer_perpustakaan.py
import datetime
import pandas as pd
from model import Peminjaman
import database # Impor modul database kita
from konfigurasi import DENDA_PER_HARI

class ManajerPerpustakaan:
    """Mengelola logika bisnis peminjaman buku."""
    _db_setup_done = False # Flag untuk memastikan setup DB hanya dicek sekali per sesi

    def __init__(self):
        if not ManajerPerpustakaan._db_setup_done:
            print("[ManajerPerpustakaan] Melakukan pengecekan/setup database awal...")
            if database.setup_database_initial(): # Panggil fungsi setup dari database.py
                ManajerPerpustakaan._db_setup_done = True
                print("[ManajerPerpustakaan] Database siap.")
            else:
                print("[ManajerPerpustakaan] KRITIKAL: Setup database awal GAGAL!")

    def tambah_peminjaman(self, peminjaman: Peminjaman) -> bool:
        if not isinstance(peminjaman, Peminjaman) or not peminjaman.judul_buku or not peminjaman.peminjam:
            return False
        sql = """
        INSERT INTO peminjaman (judul_buku, peminjam, kategori, tanggal_pinjam, tanggal_kembali_seharusnya, tanggal_kembali_aktual, denda)
        VALUES (?, ?, ?, ?, ?, ?, ?)
        """
        params = (peminjaman.judul_buku, peminjaman.peminjam, peminjaman.kategori,
                  peminjaman.tanggal_pinjam.strftime("%Y-%m-%d"),
                  peminjaman.tanggal_kembali_seharusnya.strftime("%Y-%m-%d"),
                  peminjaman.tanggal_kembali_aktual.strftime("%Y-%m-%d") if peminjaman.tanggal_kembali_aktual else None,
                  peminjaman.denda)
        last_id = database.execute_query(sql, params)
        if last_id is not None:
            peminjaman.id = last_id; return True
        return False

    def update_pengembalian(self, id_peminjaman: int, tanggal_kembali_aktual: datetime.date) -> bool:
        """Mengupdate tanggal kembali aktual dan menghitung denda."""
        # Ambil data peminjaman terlebih dahulu untuk mendapatkan tanggal_kembali_seharusnya
        sql_select = "SELECT tanggal_kembali_seharusnya FROM peminjaman WHERE id = ?"
        result = database.fetch_query(sql_select, (id_peminjaman,), fetch_all=False)
        if not result:
            print(f"Peminjaman dengan ID {id_peminjaman} tidak ditemukan.")
            return False

        # Perbaikan di sini: Ambil tanggal_kembali_seharusnya sebagai objek date langsung
        # Jika row_factory disetel ke sqlite3.Row dan detect_types=sqlite3.PARSE_DECLTYPES,
        # maka kolom DATE akan otomatis diubah menjadi datetime.date objek.
        # Jadi, cukup ambil nilainya.
        tanggal_kembali_seharusnya = result['tanggal_kembali_seharusnya'] # Akses berdasarkan nama kolom
        
        # Pastikan tanggal_kembali_seharusnya memang objek datetime.date
        if not isinstance(tanggal_kembali_seharusnya, datetime.date):
            # Jika tidak, mungkin ada masalah dengan detect_types atau row_factory.
            # Sebagai fallback, kita bisa mencoba parsing jika masih string.
            try:
                tanggal_kembali_seharusnya = datetime.datetime.strptime(tanggal_kembali_seharusnya, "%Y-%m-%d").date()
            except (TypeError, ValueError):
                print(f"ERROR: tanggal_kembali_seharusnya tidak dalam format date atau string YYYY-MM-DD.")
                return False

        # Hitung denda
        denda = 0.0
        if tanggal_kembali_aktual > tanggal_kembali_seharusnya:
            selisih_hari = (tanggal_kembali_aktual - tanggal_kembali_seharusnya).days
            denda = selisih_hari * DENDA_PER_HARI

        sql_update = """
        UPDATE peminjaman
        SET tanggal_kembali_aktual = ?, denda = ?
        WHERE id = ?
        """
        params = (tanggal_kembali_aktual.strftime("%Y-%m-%d"), denda, id_peminjaman)
        # execute_query mengembalikan None jika berhasil untuk UPDATE
        return database.execute_query(sql_update, params) is not None

    def hapus_peminjaman(self, id_peminjaman: int) -> bool:
        """Menghapus peminjaman berdasarkan ID."""
        sql = "DELETE FROM peminjaman WHERE id = ?"
        result = database.execute_query(sql, (id_peminjaman,))
        return result is not None # execute_query mengembalikan None jika berhasil untuk DELETE

    def get_semua_peminjaman_obj(self) -> list[Peminjaman]:
        sql = "SELECT id, judul_buku, peminjam, kategori, tanggal_pinjam, tanggal_kembali_seharusnya, tanggal_kembali_aktual, denda FROM peminjaman ORDER BY tanggal_pinjam DESC, id DESC"
        rows = database.fetch_query(sql, fetch_all=True)
        peminjaman_list = []
        if rows:
            for row in rows:
                peminjaman_list.append(Peminjaman(
                    id_peminjaman=row['id'],
                    judul_buku=row['judul_buku'],
                    peminjam=row['peminjam'],
                    kategori=row['kategori'],
                    tanggal_pinjam=row['tanggal_pinjam'],
                    tanggal_kembali_seharusnya=row['tanggal_kembali_seharusnya'],
                    tanggal_kembali_aktual=row['tanggal_kembali_aktual'],
                    denda=row['denda']
                ))
        return peminjaman_list

    def get_dataframe_peminjaman(self, filter_status: str = "Semua") -> pd.DataFrame:
        query = "SELECT id, judul_buku, peminjam, kategori, tanggal_pinjam, tanggal_kembali_seharusnya, tanggal_kembali_aktual, denda FROM peminjaman"
        params = None
        if filter_status == "Belum Kembali":
            query += " WHERE tanggal_kembali_aktual IS NULL"
        elif filter_status == "Sudah Kembali":
            query += " WHERE tanggal_kembali_aktual IS NOT NULL"
        query += " ORDER BY tanggal_pinjam DESC, id DESC"

        df = database.get_dataframe(query, params=params)
        if not df.empty:
            try:
                import locale; locale.setlocale(locale.LC_ALL, 'id_ID.UTF-8')
                df['Denda (Rp)'] = df['denda'].map(lambda x: locale.currency(x or 0, grouping=True, symbol='Rp ')[:-3])
            except:
                df['Denda (Rp)'] = df['denda'].map(lambda x: f"Rp {x or 0:.0f}".replace(",", "."))

            # Format tanggal
            df['Tanggal Pinjam'] = pd.to_datetime(df['tanggal_pinjam']).dt.strftime('%d %b %Y')
            df['Harus Kembali'] = pd.to_datetime(df['tanggal_kembali_seharusnya']).dt.strftime('%d %b %Y')
            df['Aktual Kembali'] = df['tanggal_kembali_aktual'].apply(
                lambda x: pd.to_datetime(x).strftime('%d %b %Y') if pd.notnull(x) else 'Belum Kembali'
            )

            df = df[['id', 'judul_buku', 'peminjam', 'kategori', 'Tanggal Pinjam', 'Harus Kembali', 'Aktual Kembali', 'Denda (Rp)']]
        return df

    def hitung_total_denda(self, periode: str = "Semua Waktu") -> float:
        sql = "SELECT SUM(denda) FROM peminjaman"
        params = []
        if periode == "Hari Ini":
            sql += " WHERE tanggal_kembali_aktual = ?"
            params.append(datetime.date.today().strftime("%Y-%m-%d"))
        elif periode == "Bulan Ini":
            sql += " WHERE STRFTIME('%Y-%m', tanggal_kembali_aktual) = STRFTIME('%Y-%m', ?)"
            params.append(datetime.date.today().strftime("%Y-%m-%d"))
        elif periode == "Tahun Ini":
            sql += " WHERE STRFTIME('%Y', tanggal_kembali_aktual) = STRFTIME('%Y', ?)"
            params.append(datetime.date.today().strftime("%Y-%m-%d"))

        result = database.fetch_query(sql, params=tuple(params) if params else None, fetch_all=False)
        if result and result[0] is not None:
            return float(result[0])
        return 0.0

    def get_denda_per_kategori(self, periode: str = "Semua Waktu") -> dict:
        hasil = {}
        sql = "SELECT kategori, SUM(denda) FROM peminjaman WHERE denda > 0"
        params = []
        if periode == "Hari Ini":
            sql += " AND tanggal_kembali_aktual = ?"
            params.append(datetime.date.today().strftime("%Y-%m-%d"))
        elif periode == "Bulan Ini":
            sql += " AND STRFTIME('%Y-%m', tanggal_kembali_aktual) = STRFTIME('%Y-%m', ?)"
            params.append(datetime.date.today().strftime("%Y-%m-%d"))
        elif periode == "Tahun Ini":
            sql += " AND STRFTIME('%Y', tanggal_kembali_aktual) = STRFTIME('%Y', ?)"
            params.append(datetime.date.today().strftime("%Y-%m-%d"))

        sql += " GROUP BY kategori ORDER BY SUM(denda) DESC"
        rows = database.fetch_query(sql, params=tuple(params) if params else None, fetch_all=True)
        if rows:
            for row in rows:
                kategori = row['kategori'] if row['kategori'] else "Lainnya";
                jumlah_denda = float(row[1]) if row[1] is not None else 0.0
                hasil[kategori] = jumlah_denda
        return hasil