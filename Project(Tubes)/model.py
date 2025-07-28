# model.py
import datetime

class Peminjaman:
    """Merepresentasikan satu entitas peminjaman buku."""
    def __init__(self, judul_buku: str, peminjam: str, kategori: str, tanggal_pinjam: datetime.date | str, # Tambahkan 'kategori' di sini
                 tanggal_kembali_seharusnya: datetime.date | str,
                 tanggal_kembali_aktual: datetime.date | str | None = None,
                 denda: float = 0.0, id_peminjaman: int | None = None):

        self.id = id_peminjaman
        self.judul_buku = str(judul_buku).strip()
        self.peminjam = str(peminjam).strip()
        self.kategori = str(kategori).strip() # Inisialisasi kategori

        if isinstance(tanggal_pinjam, datetime.date):
            self.tanggal_pinjam = tanggal_pinjam
        elif isinstance(tanggal_pinjam, str):
            try: self.tanggal_pinjam = datetime.datetime.strptime(tanggal_pinjam, "%Y-%m-%d").date()
            except ValueError: self.tanggal_pinjam = datetime.date.today(); print(f"Peringatan: Format tgl pinjam '{tanggal_pinjam}' salah.")
        else: self.tanggal_pinjam = datetime.date.today(); print(f"Peringatan: Tipe tgl pinjam '{type(tanggal_pinjam)}' tidak valid.")

        if isinstance(tanggal_kembali_seharusnya, datetime.date):
            self.tanggal_kembali_seharusnya = tanggal_kembali_seharusnya
        elif isinstance(tanggal_kembali_seharusnya, str):
            try: self.tanggal_kembali_seharusnya = datetime.datetime.strptime(tanggal_kembali_seharusnya, "%Y-%m-%d").date()
            except ValueError: self.tanggal_kembali_seharusnya = self.tanggal_pinjam + datetime.timedelta(days=7); print(f"Peringatan: Format tgl kembali seharusnya '{tanggal_kembali_seharusnya}' salah.")
        else: self.tanggal_kembali_seharusnya = self.tanggal_pinjam + datetime.timedelta(days=7); print(f"Peringatan: Tipe tgl kembali seharusnya '{type(tanggal_kembali_seharusnya)}' tidak valid.")

        if isinstance(tanggal_kembali_aktual, datetime.date):
            self.tanggal_kembali_aktual = tanggal_kembali_aktual
        elif isinstance(tanggal_kembali_aktual, str):
            try: self.tanggal_kembali_aktual = datetime.datetime.strptime(tanggal_kembali_aktual, "%Y-%m-%d").date()
            except ValueError: self.tanggal_kembali_aktual = None; print(f"Peringatan: Format tgl kembali aktual '{tanggal_kembali_aktual}' salah.")
        else: self.tanggal_kembali_aktual = None

        self.denda = float(denda)

    def hitung_denda(self, denda_per_hari: float) -> float:
        if self.tanggal_kembali_aktual and self.tanggal_kembali_aktual > self.tanggal_kembali_seharusnya:
            selisih_hari = (self.tanggal_kembali_aktual - self.tanggal_kembali_seharusnya).days
            return selisih_hari * denda_per_hari
        return 0.0

    def __repr__(self) -> str:
        tgl_aktual_str = self.tanggal_kembali_aktual.strftime('%Y-%m-%d') if self.tanggal_kembali_aktual else "Belum Kembali"
        return f"Peminjaman(ID:{self.id}, Judul:'{self.judul_buku}', Peminjam:'{self.peminjam}', Kat:'{self.kategori}', Pinjam:{self.tanggal_pinjam.strftime('%Y-%m-%d')}, Kembali Seharusnya:{self.tanggal_kembali_seharusnya.strftime('%Y-%m-%d')}, Kembali Aktual:{tgl_aktual_str}, Denda:{self.denda:.0f})"

    def to_dict(self) -> dict:
        return {
            "judul_buku": self.judul_buku,
            "peminjam": self.peminjam,
            "kategori": self.kategori,
            "tanggal_pinjam": self.tanggal_pinjam.strftime("%Y-%m-%d"),
            "tanggal_kembali_seharusnya": self.tanggal_kembali_seharusnya.strftime("%Y-%m-%d"),
            "tanggal_kembali_aktual": self.tanggal_kembali_aktual.strftime("%Y-%m-%d") if self.tanggal_kembali_aktual else None,
            "denda": self.denda
        }