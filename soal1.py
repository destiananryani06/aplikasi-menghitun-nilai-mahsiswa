"""
UAS Pemrograman Integratif - Soal 1 [POIN: 60]
Aplikasi Penghitung Nilai Otomatis Mahasiswa
Dibuat dengan: streamlit, pandas, datetime, csv, os
"""

import streamlit as st
import pandas as pd
import datetime
import csv
import os
from io import BytesIO

# =========================================================
# KONFIGURASI DASAR
# =========================================================
st.set_page_config(
    page_title="Aplikasi Penghitung Nilai Mahasiswa",
    page_icon="🎓",
    layout="wide"
)

DATA_FILE = "data_nilai.csv"
KOLOM = [
    "NIM", "Nama", "Prodi", "Semester",
    "MK1_Nama", "MK1_Nilai", "MK2_Nama", "MK2_Nilai",
    "MK3_Nama", "MK3_Nilai", "MK4_Nama", "MK4_Nilai",
    "MK5_Nama", "MK5_Nilai", "MK6_Nama", "MK6_Nilai",
    "Rata_Rata", "Keterangan", "Tanggal_Input"
]

JUMLAH_MK = 6  # disesuaikan dengan jumlah mata kuliah semester 2

# Daftar mata kuliah semester 2 (sudah ditetapkan/fixed)
MATA_KULIAH = [
    "Matematika Dasar",
    "Fisika",
    "Pancasila",
    "Arkom",
    "Algoritma",
    "Arsitektur",
]

# =========================================================
# CSS - TAMPILAN KUSTOM
# =========================================================
st.markdown("""
<style>
    /* Latar belakang halaman */
    .stApp {
        background-color: #f4f6fb;
    }

    /* Sidebar */
    section[data-testid="stSidebar"] {
        background: linear-gradient(180deg, #1e2a5e 0%, #2d3f8f 100%);
    }
    section[data-testid="stSidebar"] * {
        color: #f0f2ff !important;
    }
    section[data-testid="stSidebar"] label div[data-testid="stMarkdownContainer"] p {
        font-size: 15px;
        font-weight: 500;
    }
    section[data-testid="stSidebar"] hr {
        border-color: rgba(255,255,255,0.25);
    }

    /* Radio menu jadi tampak seperti kartu */
    div[role="radiogroup"] > label {
        background-color: rgba(255,255,255,0.08);
        padding: 10px 14px;
        border-radius: 10px;
        margin-bottom: 6px;
        transition: 0.2s;
    }
    div[role="radiogroup"] > label:hover {
        background-color: rgba(255,255,255,0.2);
    }

    /* Banner judul halaman */
    .page-banner {
        background: linear-gradient(90deg, #3a4bb5 0%, #6c5ce7 100%);
        padding: 28px 32px;
        border-radius: 16px;
        margin-bottom: 24px;
        box-shadow: 0 4px 14px rgba(58,75,181,0.25);
    }
    .page-banner h1 {
        color: white;
        margin: 0;
        font-size: 30px;
    }
    .page-banner p {
        color: #e4e6ff;
        margin: 6px 0 0 0;
        font-size: 15px;
    }

    /* Kartu metrik custom */
    .metric-card {
        background: white;
        border-radius: 14px;
        padding: 18px 20px;
        box-shadow: 0 2px 10px rgba(0,0,0,0.06);
        border-left: 6px solid #6c5ce7;
        text-align: left;
    }
    .metric-card .label {
        font-size: 13px;
        color: #888;
        font-weight: 600;
        text-transform: uppercase;
        letter-spacing: 0.5px;
    }
    .metric-card .value {
        font-size: 30px;
        font-weight: 700;
        color: #2d3142;
        margin-top: 4px;
    }
    .metric-blue   { border-left-color: #3a86ff; }
    .metric-green  { border-left-color: #2ecc71; }
    .metric-red    { border-left-color: #ff4d6d; }
    .metric-purple { border-left-color: #6c5ce7; }

    /* Section header */
    .section-title {
        font-size: 20px;
        font-weight: 700;
        color: #2d3142;
        margin: 18px 0 10px 0;
        border-left: 5px solid #6c5ce7;
        padding-left: 10px;
    }

    /* Tombol */
    .stButton > button, .stFormSubmitButton > button {
        background-color: #6c5ce7;
        color: white;
        border-radius: 8px;
        border: none;
        padding: 8px 20px;
        font-weight: 600;
        transition: 0.2s;
    }
    .stButton > button:hover, .stFormSubmitButton > button:hover {
        background-color: #574fd6;
        color: white;
    }

    .stDownloadButton > button {
        background-color: #2ecc71;
        color: white;
        border-radius: 8px;
        border: none;
        font-weight: 600;
    }
    .stDownloadButton > button:hover {
        background-color: #27ae60;
        color: white;
    }
</style>
""", unsafe_allow_html=True)


def banner(title, subtitle):
    st.markdown(f"""
    <div class="page-banner">
        <h1>{title}</h1>
        <p>{subtitle}</p>
    </div>
    """, unsafe_allow_html=True)


def metric_card(col, label, value, color_class=""):
    with col:
        st.markdown(f"""
        <div class="metric-card {color_class}">
            <div class="label">{label}</div>
            <div class="value">{value}</div>
        </div>
        """, unsafe_allow_html=True)


def section_title(text):
    st.markdown(f'<div class="section-title">{text}</div>', unsafe_allow_html=True)


def styled_table(df):
    """Tabel dengan pewarnaan hijau/merah pada kolom Keterangan."""
    def warnai(val):
        if val == "Lulus":
            return "background-color:#e6f9ee; color:#1e824c; font-weight:600;"
        elif val == "Tidak Lulus":
            return "background-color:#fdecea; color:#c0392b; font-weight:600;"
        return ""

    if "Keterangan" in df.columns:
        styler = df.style
        if hasattr(styler, "map"):
            styler = styler.map(warnai, subset=["Keterangan"])
        else:
            styler = styler.applymap(warnai, subset=["Keterangan"])
        st.dataframe(styler, use_container_width=True)
    else:
        st.dataframe(df, use_container_width=True)


# =========================================================
# FUNGSI - FUNGSI DATA (CSV, os)
# =========================================================
def init_file():
    """Membuat file CSV data jika belum ada."""
    if not os.path.exists(DATA_FILE):
        with open(DATA_FILE, mode="w", newline="", encoding="utf-8") as f:
            writer = csv.writer(f)
            writer.writerow(KOLOM)


def load_data():
    """Membaca seluruh data nilai dari CSV ke DataFrame."""
    init_file()
    try:
        df = pd.read_csv(DATA_FILE, dtype={"NIM": str})
    except pd.errors.EmptyDataError:
        df = pd.DataFrame(columns=KOLOM)
    return df


def simpan_data(row_dict):
    """Menyimpan satu baris data baru ke CSV (fitur Simpan Data)."""
    init_file()
    df = load_data()

    if not df.empty and row_dict["NIM"] in df["NIM"].astype(str).values:
        df = df[df["NIM"].astype(str) != row_dict["NIM"]]
        df = pd.concat([df, pd.DataFrame([row_dict])], ignore_index=True)
        df.to_csv(DATA_FILE, index=False)
        return "update"
    else:
        with open(DATA_FILE, mode="a", newline="", encoding="utf-8") as f:
            writer = csv.writer(f)
            writer.writerow([row_dict[k] for k in KOLOM])
        return "baru"


def hitung_keterangan(rata, batas_lulus=60):
    """Menentukan keterangan lulus/tidak berdasarkan rata-rata nilai (KKM = 60)."""
    return "Lulus" if rata >= batas_lulus else "Tidak Lulus"


def to_excel_bytes(df):
    """Mengonversi DataFrame ke file Excel (bytes) untuk diunduh."""
    output = BytesIO()
    with pd.ExcelWriter(output, engine="openpyxl") as writer:
        df.to_excel(writer, index=False, sheet_name="Laporan Nilai")
    return output.getvalue()


# =========================================================
# SIDEBAR - MENU / DASHBOARD NAVIGASI
# =========================================================
st.sidebar.markdown("## 🎓 Menu Aplikasi")
menu = st.sidebar.radio(
    "Pilih Menu",
    ["📊 Dashboard", "📝 Tambah Nilai", "📋 Data Nilai", "📥 Laporan"],
    label_visibility="collapsed"
)
menu = menu.split(" ", 1)[1]  # ambil teks tanpa emoji untuk logika if/elif

st.sidebar.markdown("---")
st.sidebar.caption("UAS Pemrograman Integratif")
st.sidebar.caption("Aplikasi Penghitung Nilai Otomatis")

df_all = load_data()

# =========================================================
# MENU 1: DASHBOARD
# =========================================================
if menu == "Dashboard":
    banner("📊 Dashboard Penilaian Mahasiswa", "Ringkasan data nilai mahasiswa semester 2")

    total_mhs = len(df_all)
    rata_keseluruhan = round(df_all["Rata_Rata"].astype(float).mean(), 2) if total_mhs > 0 else 0
    lulus = int((df_all["Keterangan"] == "Lulus").sum()) if total_mhs > 0 else 0
    tidak_lulus = int((df_all["Keterangan"] == "Tidak Lulus").sum()) if total_mhs > 0 else 0

    c1, c2, c3, c4 = st.columns(4)
    metric_card(c1, "Total Mahasiswa", total_mhs, "metric-blue")
    metric_card(c2, "Rata-Rata Keseluruhan", rata_keseluruhan, "metric-purple")
    metric_card(c3, "Lulus", lulus, "metric-green")
    metric_card(c4, "Tidak Lulus", tidak_lulus, "metric-red")

    st.write("")

    if total_mhs > 0:
        section_title("📈 Distribusi Kelulusan")
        ket_count = df_all["Keterangan"].value_counts()
        st.bar_chart(ket_count, color="#6c5ce7")

        section_title("🕓 Data Terbaru")
        styled_table(df_all.tail(5))
    else:
        st.info("Belum ada data. Silakan tambahkan data nilai pada menu 'Tambah Nilai'.")

# =========================================================
# MENU 2: TAMBAH NILAI (INPUT DATA)
# =========================================================
elif menu == "Tambah Nilai":
    banner("📝 Tambah / Input Data Nilai", "Isi data mahasiswa dan nilai mata kuliah semester 2")

    with st.form("form_nilai", clear_on_submit=True):
        section_title("👤 Data Mahasiswa")
        col1, col2 = st.columns(2)
        with col1:
            nim = st.text_input("NIM")
            nama = st.text_input("Nama Mahasiswa")
        with col2:
            prodi = st.text_input("Program Studi", value="Teknologi Informasi")
            semester = st.selectbox("Semester", list(range(1, 9)), index=1)

        section_title(f"📚 Nilai Mata Kuliah ({JUMLAH_MK} Mata Kuliah Semester {semester})")
        mk_nama_list = MATA_KULIAH
        mk_nilai_list = []

        cols = st.columns(2)
        for i, mk_nama in enumerate(MATA_KULIAH):
            with cols[i % 2]:
                mk_nilai = st.number_input(
                    f"📖 {mk_nama}", min_value=0.0, max_value=100.0,
                    value=0.0, step=0.5, key=f"mk_nilai_{i+1}"
                )
            mk_nilai_list.append(mk_nilai)

        st.write("")
        submitted = st.form_submit_button("💾 Simpan Data")

        if submitted:
            if not nim or not nama or not prodi:
                st.error("NIM, Nama, dan Prodi wajib diisi.")
            else:
                rata = round(sum(mk_nilai_list) / JUMLAH_MK, 2)
                keterangan = hitung_keterangan(rata)

                row = {"NIM": nim, "Nama": nama, "Prodi": prodi, "Semester": semester}
                for i in range(JUMLAH_MK):
                    row[f"MK{i+1}_Nama"] = mk_nama_list[i]
                    row[f"MK{i+1}_Nilai"] = mk_nilai_list[i]
                row["Rata_Rata"] = rata
                row["Keterangan"] = keterangan
                row["Tanggal_Input"] = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")

                status = simpan_data(row)
                emoji_status = "✅" if keterangan == "Lulus" else "⚠️"
                if status == "baru":
                    st.success(f"{emoji_status} Data untuk **{nama}** ({nim}) berhasil disimpan. "
                                f"Rata-rata: **{rata}**, Status: **{keterangan}**")
                else:
                    st.success(f"{emoji_status} Data untuk **{nama}** ({nim}) berhasil diperbarui. "
                                f"Rata-rata: **{rata}**, Status: **{keterangan}**")

# =========================================================
# MENU 3: DATA NILAI (TAMPIL DATA + PENCARIAN DATA)
# =========================================================
elif menu == "Data Nilai":
    banner("📋 Data Nilai Mahasiswa", "Lihat, cari, dan kelola seluruh data nilai yang tersimpan")

    if df_all.empty:
        st.info("Belum ada data nilai yang tersimpan.")
    else:
        section_title("🔍 Pencarian Data")
        keyword = st.text_input("Cari berdasarkan NIM atau Nama Mahasiswa", placeholder="Ketik NIM atau nama...")

        df_show = df_all.copy()
        if keyword:
            mask = (
                df_show["NIM"].astype(str).str.contains(keyword, case=False, na=False)
                | df_show["Nama"].astype(str).str.contains(keyword, case=False, na=False)
            )
            df_show = df_show[mask]
            st.caption(f"Ditemukan **{len(df_show)}** data untuk pencarian '{keyword}'.")

        section_title("📄 Tabel Nilai")
        tampil_cols = ["NIM", "Nama", "Prodi", "Semester",
                        "MK1_Nilai", "MK2_Nilai", "MK3_Nilai",
                        "MK4_Nilai", "MK5_Nilai", "MK6_Nilai",
                        "Rata_Rata", "Keterangan"]
        df_display = df_show[tampil_cols].rename(columns={
            "MK1_Nilai": "Matematika Dasar", "MK2_Nilai": "Fisika", "MK3_Nilai": "Pancasila",
            "MK4_Nilai": "Arkom", "MK5_Nilai": "Algoritma", "MK6_Nilai": "Arsitektur",
            "Rata_Rata": "Rata-Rata"
        })
        styled_table(df_display)

        st.write("")
        section_title("🗑️ Hapus Data")
        nim_hapus = st.selectbox("Pilih NIM yang ingin dihapus", [""] + df_all["NIM"].astype(str).tolist())
        if st.button("Hapus Data Terpilih") and nim_hapus:
            df_new = df_all[df_all["NIM"].astype(str) != nim_hapus]
            df_new.to_csv(DATA_FILE, index=False)
            st.success(f"Data dengan NIM {nim_hapus} berhasil dihapus.")
            st.rerun()

# =========================================================
# MENU 4: LAPORAN (DOWNLOAD EXCEL/CSV)
# =========================================================
elif menu == "Laporan":
    banner("📥 Laporan Nilai Mahasiswa", "Unduh seluruh data nilai dalam format Excel atau CSV")

    if df_all.empty:
        st.info("Belum ada data untuk dibuat laporan.")
    else:
        styled_table(df_all)

        st.write("")
        col1, col2 = st.columns(2)
        with col1:
            excel_data = to_excel_bytes(df_all)
            st.download_button(
                label="⬇️ Download Laporan Excel",
                data=excel_data,
                file_name=f"laporan_nilai_{datetime.date.today()}.xlsx",
                mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
            )
        with col2:
            csv_data = df_all.to_csv(index=False).encode("utf-8")
            st.download_button(
                label="⬇️ Download Laporan CSV",
                data=csv_data,
                file_name=f"laporan_nilai_{datetime.date.today()}.csv",
                mime="text/csv"
            )