# perpustakaan_app.py
import streamlit as st
import datetime
import pandas as pd
import locale

# --- Pengaturan Locale (Opsional, untuk format mata uang) ---
try:
    locale.setlocale(locale.LC_ALL, 'id_ID.UTF-8')
except locale.Error:
    try:
        locale.setlocale(locale.LC_ALL, 'Indonesian_Indonesia.1252')
    except:
        print("Locale id_ID/Indonesian tidak tersedia.")

def format_rp(angka):
    try:
        return locale.currency(angka or 0, grouping=True, symbol='Rp ')[:-3]
    except:
        return f"Rp {angka or 0:.0f}".replace(",", ".") # fallback jika locale gagal

# --- Import Modul Aplikasi ---
try:
    from model import Peminjaman
    from manajer_perpustakaan import ManajerPerpustakaan
    from konfigurasi import KATEGORI_BUKU, DENDA_PER_HARI # Ambil list kategori dan denda
except ImportError as e:
    st.error(f"Gagal mengimpor modul: {e}. Pastikan file .py lain ada.")
    st.stop()


# --- Inisialisasi Pengelola Perpustakaan (Gunakan Cache) ---
@st.cache_resource
def get_perpustakaan_manager():
    print(">>> STREAMLIT: (Cache Resource) Menginisialisasi ManajerPerpustakaan...")
    return ManajerPerpustakaan() # Ini akan memicu cek DB/Tabel di __init__
manajer_perpustakaan = get_perpustakaan_manager()

# --- Custom CSS untuk Tema Warna (DIHAPUS, Kembali ke Default Streamlit) ---
# st.markdown("""
#     <style>
#     .stApp {
#         background-color: #F0F2F6; /* Light gray background */
#     }
#     .css-1fv8s86 { /* Sidebar background */
#         background-color: #4A4F9E; /* Victoria */
#     }
#     .css-1d391kg { /* Main content background when in narrow mode */
#         background-color: #F0F2F6;
#     }
#     .st-emotion-cache-1wvf7t3 { /* Sidebar text color */
#         color: white;
#     }
#     .st-emotion-cache-1jmve3k { /* Sidebar radio button active color */
#         background-color: #4F7ABB; /* Steel Blue */
#         color: white;
#     }
#     .st-emotion-cache-16txt4z { /* Header color */
#         color: #4A4F9E; /* Victoria */
#     }
#     h1, h2, h3, h4, h5, h6 {
#         color: #4A4F9E; /* Victoria for all headers */
#     }
#     .stButton>button {
#         background-color: #4F7ABB; /* Steel Blue */
#         color: white;
#         border-radius: 5px;
#         border: none;
#         padding: 10px 20px;
#     }
#     .stButton>button:hover {
#         background-color: #3A699A; /* Darker Steel Blue on hover */
#         color: white;
#     }
#     .stForm {
#         background-color: white;
#         padding: 20px;
#         border-radius: 10px;
#         box-shadow: 0 4px 8px 0 rgba(0,0,0,0.2);
#     }
#     </style>
#     """, unsafe_allow_html=True)


# Fungsi untuk menangani perubahan pilihan tanggal di halaman ringkasan
def handle_filter_change():
    st.cache_data.clear()

# --- Fungsi Halaman/UI ---
def halaman_pinjam_buku(manajer: ManajerPerpustakaan):
    st.header("📚 Pinjam Buku Baru")
    with st.form("form_peminjaman_baru", clear_on_submit=True):
        col1, col2 = st.columns(2)
        with col1:
            deskripsi = st.text_input("Judul Buku*", placeholder="Contoh: Filosofi Teras") # Ganti 'deskripsi' ke 'judul_buku'
        with col2:
            peminjam = st.text_input("Nama Peminjam*", placeholder="Contoh: Budi Santoso")

        col3, col4 = st.columns(2)
        with col3:
            kategori = st.selectbox("Kategori Buku*", KATEGORI_BUKU, index=0)
        with col4:
            tanggal_pinjam = st.date_input("Tanggal Pinjam*:", value=datetime.date.today())

        tanggal_kembali_seharusnya = st.date_input("Tanggal Kembali Seharusnya*:", value=tanggal_pinjam + datetime.timedelta(days=7))

        submitted = st.form_submit_button("💾 Simpan Peminjaman")
        if submitted:
            if not deskripsi: st.warning("Judul buku wajib!", icon="⚠️") # Ganti 'deskripsi' ke 'judul_buku'
            elif not peminjam: st.warning("Nama peminjam wajib!", icon="⚠️")
            # --- Validasi Tanggal Tambahan (Opsional) ---
            elif not isinstance(tanggal_pinjam, datetime.date):
                st.warning("Format tanggal pinjam tidak valid.", icon="⚠️")
            elif not isinstance(tanggal_kembali_seharusnya, datetime.date):
                st.warning("Format tanggal kembali seharusnya tidak valid.", icon="⚠️")
            # --- Akhir Validasi Tanggal Tambahan ---
            else:
                with st.spinner("Menyimpan..."):
                    tx = Peminjaman(
                        judul_buku=deskripsi, # Ganti 'deskripsi' ke 'judul_buku'
                        peminjam=peminjam,
                        kategori=kategori,
                        tanggal_pinjam=tanggal_pinjam,
                        tanggal_kembali_seharusnya=tanggal_kembali_seharusnya,
                        tanggal_kembali_aktual=None,
                        denda=0.0
                    )
                    if manajer.tambah_peminjaman(tx):
                        st.success(f"OK! Peminjaman '{deskripsi}' oleh {peminjam} disimpan.", icon="✅") # Ganti 'deskripsi' ke 'judul_buku'
                        st.cache_data.clear()
                        st.rerun()
                    else:
                        st.error("Gagal menyimpan peminjaman.", icon="❌")

def halaman_riwayat_peminjaman(manajer: ManajerPerpustakaan):
    st.subheader("Detail Semua Peminjaman Buku")

    col_filter, col_refresh = st.columns([2, 1])
    with col_filter:
        filter_status = st.selectbox("Filter Status Peminjaman:", ["Semua", "Belum Kembali", "Sudah Kembali"], key="filter_status_peminjaman", on_change=handle_filter_change)
    with col_refresh:
        st.write("") # Spacer
        if st.button("🔄 Refresh Riwayat", key="refresh_riwayat_btn"):
            st.cache_data.clear()
            st.rerun()

    @st.cache_data
    def get_df_peminjaman(status_filter):
        with st.spinner("Memuat riwayat peminjaman..."):
            return manajer.get_dataframe_peminjaman(filter_status=status_filter)

    df_peminjaman = get_df_peminjaman(filter_status)

    if df_peminjaman.empty:
        st.info("Belum ada data peminjaman untuk filter ini.")
    else:
        st.dataframe(df_peminjaman, use_container_width=True, hide_index=True)

        st.markdown("---")
        st.subheader("Update Pengembalian / Hapus Peminjaman")

        col_update, col_delete = st.columns(2)
        with col_update:
            st.markdown("##### Update Pengembalian")
            id_update = st.number_input("ID Peminjaman untuk Update:",
                                        min_value=1,
                                        max_value=int(df_peminjaman['id'].max()) if not df_peminjaman.empty else 1,
                                        step=1,
                                        value=1,
                                        key="id_update_input")
            tanggal_kembali_aktual = st.date_input("Tanggal Kembali Aktual:",
                                                   value=datetime.date.today(),
                                                   key="tgl_kembali_aktual_input")
            if st.button("✅ Update Pengembalian", key="update_pengembalian_btn"):
                with st.spinner(f"Mengupdate peminjaman ID {id_update}..."):
                    if manajer.update_pengembalian(int(id_update), tanggal_kembali_aktual):
                        st.success(f"Peminjaman ID {id_update} berhasil diupdate.", icon="✅")
                        st.cache_data.clear()
                        st.rerun()
                    else:
                        st.error(f"Gagal mengupdate peminjaman ID {id_update}. Pastikan ID benar dan belum dikembalikan.", icon="❌")

        with col_delete:
            st.markdown("##### Hapus Peminjaman")
            id_to_delete = st.number_input("ID Peminjaman untuk Dihapus:",
                                           min_value=1,
                                           max_value=int(df_peminjaman['id'].max()) if not df_peminjaman.empty else 1,
                                           step=1,
                                           value=1,
                                           key="id_delete_input")
            if st.button("🗑️ Hapus Peminjaman Terpilih", key="delete_button"):
                st.session_state.confirm_delete = True

            if st.session_state.get('confirm_delete', False):
                st.warning(f"Anda yakin ingin menghapus peminjaman dengan ID: **{id_to_delete}**?", icon="⚠️")
                col_confirm1, col_confirm2 = st.columns(2)
                with col_confirm1:
                    if st.button("✅ Konfirmasi Hapus", key="confirm_delete_yes"):
                        with st.spinner(f"Menghapus peminjaman ID {id_to_delete}..."):
                            if manajer.hapus_peminjaman(int(id_to_delete)):
                                st.success(f"Peminjaman ID {id_to_delete} berhasil dihapus.", icon="✅")
                                st.cache_data.clear()
                                st.session_state.confirm_delete = False
                                st.rerun()
                            else:
                                st.error(f"Gagal menghapus peminjaman ID {id_to_delete}.", icon="❌")
                                st.session_state.confirm_delete = False
                with col_confirm2:
                    if st.button("❌ Batal", key="confirm_delete_no"):
                        st.session_state.confirm_delete = False
                        st.info("Penghapusan dibatalkan.")
                        st.rerun()


def halaman_ringkasan_denda(manajer: ManajerPerpustakaan):
    st.subheader("Ringkasan Denda Peminjaman")
    col_filter1, col_filter2 = st.columns([1, 2])
    with col_filter1:
        pilihan_periode = st.selectbox("Filter Periode Denda:", ["Semua Waktu", "Hari Ini", "Bulan Ini", "Tahun Ini"], key="filter_periode_denda", on_change=handle_filter_change)
        label_periode = f" ({pilihan_periode})"

    with col_filter2:
        @st.cache_data(ttl=300)
        def hitung_total_denda_cached(periode):
            return manajer.hitung_total_denda(periode=periode)
        total_denda = hitung_total_denda_cached(pilihan_periode)
        st.metric(label=f"Total Denda Terkumpul {label_periode}", value=format_rp(total_denda))

    st.divider()
    st.subheader(f"Denda Per Kategori Buku {label_periode}")
    @st.cache_data(ttl=300)
    def get_denda_kategori_cached(periode): return manajer.get_denda_per_kategori(periode=periode)
    with st.spinner("Memuat ringkasan denda per kategori..."):
        dict_per_kategori = get_denda_kategori_cached(pilihan_periode)

    if not dict_per_kategori:
        st.info("Tidak ada data denda untuk periode ini.")
    else:
        try:
            data_kategori = [{"Kategori": kat, "Total Denda": jml} for kat, jml in dict_per_kategori.items()]
            df_kategori = pd.DataFrame(data_kategori).sort_values(by="Total Denda", ascending=False).reset_index(drop=True)
            df_kategori['Total Denda (Rp)'] = df_kategori['Total Denda'].apply(format_rp)

            col_kat1, col_kat2 = st.columns(2)
            with col_kat1:
                st.write("Tabel:")
                st.dataframe(df_kategori[['Kategori', 'Total Denda (Rp)']], hide_index=True, use_container_width=True)
            with col_kat2:
                st.write("Grafik:")
                st.bar_chart(df_kategori.set_index('Kategori')['Total Denda'], use_container_width=True)
        except Exception as e:
            st.error(f"Gagal tampilkan ringkasan denda: {e}")

# --- Fungsi Utama Aplikasi Streamlit ---
def main():
    st.sidebar.title("📚 Manajemen Perpustakaan")
    menu_pilihan = st.sidebar.radio("Pilih Menu:", ["Pinjam Buku", "Riwayat Peminjaman", "Ringkasan Denda"], key="menu_utama")
    st.sidebar.markdown("---")
    st.sidebar.info("Aplikasi Manajemen Peminjaman Buku")
    st.sidebar.markdown(f"**Denda per hari:** {format_rp(DENDA_PER_HARI)}")


    if menu_pilihan == "Pinjam Buku":
        halaman_pinjam_buku(manajer_perpustakaan)
    elif menu_pilihan == "Riwayat Peminjaman":
        halaman_riwayat_peminjaman(manajer_perpustakaan)
    elif menu_pilihan == "Ringkasan Denda":
        halaman_ringkasan_denda(manajer_perpustakaan)

    st.markdown("---")
    st.caption("Dikembangkan dengan Streamlit & SQLite")


if __name__ == "__main__":
    main()