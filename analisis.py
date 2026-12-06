"""
================================================================================
TUGAS PROYEK: TAHAP ANALISIS DATA
File        : analisis.py
Dataset     : Perbaikan_Tipe_Data.csv
Tujuan      : Menyediakan tabel KPI utama, ringkasan per kelompok (groupby & agg),
              tabel silang (pivot_table), tren bulanan, pertumbuhan tahunan
              (pct_change), serta peringkat dan porsi kategori untuk Dashboard.
================================================================================
"""

from pathlib import Path
import pandas as pd

# ==============================================================================
# TUJUAN ANALISIS (KEBUTUHAN DASHBOARD)
# ==============================================================================
# 1. Kartu KPI utama: Total Judul Game Unik, Total Publisher & Developer Unik,
#    Total Ukuran Game (MB), Rata-rata Ukuran Game (MB), dan Rasio Digital Only.
# 2. Grafik batang & tabel ringkasan per kategori (Medium, Genre, Publisher,
#    Developer) serta tabel silang (Pivot Table) Medium x Tahun rilis.
# 3. Grafik tren rilis & total ukuran game per bulan, pertumbuhan tahunan (YoY),
#    dan penanda periode puncak.
# 4. Grafik peringkat Top 10 Game dengan Size terbesar, Top 5 Publisher dengan
#    total Size terbesar, dan grafik donat porsi distribusi Medium.

# ==============================================================================
# LANGKAH 0: PEMETAAN PERAN KOLOM
# ==============================================================================
KOLOM_TANGGAL = "ReleaseDate"                                    # Waktu
KOLOM_NILAI = "Size"                                             # Ukuran (angka)
KOLOM_KATEGORI = ["Medium", "Genre", "Publisher", "Developer"]   # Kategori
KOLOM_ID = "GamePSID"                                            # Identitas utama
KOLOM_IDENTITAS = ["ID", "GamePSID", "GameName"]                 # Identitas lengkap

FOLDER_OUTPUT = Path("hasil_analisis")
FOLDER_OUTPUT.mkdir(parents=True, exist_ok=True)

# ==============================================================================
# LANGKAH 1: MEMBACA DATA BERSIH
# ==============================================================================
df = pd.read_csv(
    Path("Data_Perbaikan")/"Perbaikan_Tipe_Data.csv",
    sep=",",
    parse_dates=[KOLOM_TANGGAL],
)

print("Ukuran dataset (baris, kolom):", df.shape)
print("\nTipe data kolom:")
print(df.dtypes)

# Pastikan kolom nilai bertipe angka dan rapikan teks kategori/identitas
df[KOLOM_NILAI] = pd.to_numeric(df[KOLOM_NILAI], errors="coerce")
for col in KOLOM_KATEGORI + ["GameName"]:
    df[col] = df[col].fillna("Tidak Diketahui").astype(str).str.strip()

# Simpan dokumentasi pemetaan kolom ke CSV
pemetaan_kolom = []
for col in df.columns:
    if col in [KOLOM_TANGGAL, "ReleaseYear"]:
        peran = "Waktu"
    elif col == KOLOM_NILAI:
        peran = "Ukuran (Angka)"
    elif col in KOLOM_KATEGORI:
        peran = "Kategori"
    elif col in KOLOM_IDENTITAS:
        peran = "Identitas"
    else:
        peran = "Atribut Pendukung"

    pemetaan_kolom.append({
        "nama_kolom": col,
        "peran_kolom": peran,
        "tipe_data": str(df[col].dtype),
        "jumlah_terisi": int(df[col].notna().sum()),
    })

pd.DataFrame(pemetaan_kolom).to_csv(
    FOLDER_OUTPUT / "01_pemetaan_kolom.csv", index=False
)

# ==============================================================================
# LANGKAH 2: KOLOM TURUNAN DARI TANGGAL
# ==============================================================================
tgl = df[KOLOM_TANGGAL]
df["tahun"] = tgl.dt.year.astype("Int64")
# Kolom bulan dibuat sebagai tanggal hari pertama tiap bulan (YYYY-MM-01)
# agar urutan periode pada grafik tren otomatis kronologis
df["bulan"] = tgl.dt.to_period("M").dt.to_timestamp()
df["kuartal"] = tgl.dt.quarter.astype("Int64")
df["nama_hari"] = tgl.dt.day_name()

df.to_csv(FOLDER_OUTPUT / "02_data_dengan_kolom_turunan.csv", index=False)

# ==============================================================================
# LANGKAH 3: PERHITUNGAN KPI UTAMA (TOTAL, JUMLAH UNIK, RASIO, RATA-RATA)
# ==============================================================================
total_size = df[KOLOM_NILAI].sum()
jumlah_game = df[KOLOM_ID].nunique()
jumlah_publisher = df.loc[df["Publisher"] != "Tidak Diketahui", "Publisher"].nunique()
jumlah_developer = df.loc[df["Developer"] != "Tidak Diketahui", "Developer"].nunique()
jumlah_digital_only = df.loc[df["Medium"] == "Digital Only", KOLOM_ID].nunique()

rasio_digital = jumlah_digital_only / jumlah_game
rata2_size = df[KOLOM_NILAI].mean()

print("\n--- RINGKASAN KPI UTAMA ---")
print(f"Total Ukuran Game : {total_size:,.0f} MB")
print(f"Jumlah Game Unik  : {jumlah_game:,} game")
print(f"Jumlah Publisher  : {jumlah_publisher:,} publisher")
print(f"Jumlah Developer  : {jumlah_developer:,} developer")
print(f"Rasio Digital Only: {rasio_digital:.1%}")
print(f"Rata-rata Ukuran  : {rata2_size:,.0f} MB")

df_kpi = pd.DataFrame([
    {"nama_kpi": "Total Judul Game Unik", "pola_rumus": "nunique()", "nilai": int(jumlah_game), "satuan": "Game"},
    {"nama_kpi": "Total Publisher Unik", "pola_rumus": "nunique()", "nilai": int(jumlah_publisher), "satuan": "Publisher"},
    {"nama_kpi": "Total Developer Unik", "pola_rumus": "nunique()", "nilai": int(jumlah_developer), "satuan": "Developer"},
    {"nama_kpi": "Total Ukuran Game (Size)", "pola_rumus": "sum()", "nilai": round(total_size, 2), "satuan": "MB"},
    {"nama_kpi": "Rata-rata Ukuran Game (Size)", "pola_rumus": "mean()", "nilai": round(rata2_size, 2), "satuan": "MB"},
    {"nama_kpi": "Rasio Game Digital Only", "pola_rumus": "rasio (digital / total)", "nilai": round(rasio_digital * 100, 2), "satuan": "Persen (%)"},
])
df_kpi.to_csv(FOLDER_OUTPUT / "03_ringkasan_kpi.csv", index=False)

# ==============================================================================
# LANGKAH 4: PENGELOMPOKAN (GROUPBY, AGG, DAN PIVOT_TABLE)
# ==============================================================================
# 4a. Groupby & Agg untuk setiap kolom Kategori (urut dari total terbesar)
for kat in KOLOM_KATEGORI:
    ringkas = (
        df.groupby(kat, as_index=False)
        .agg(
            total=(KOLOM_NILAI, "sum"),
            banyak=(KOLOM_ID, "count"),
            rata2=(KOLOM_NILAI, "mean"),
        )
        .sort_values("total", ascending=False)
        .reset_index(drop=True)
    )
    # Rasio dihitung setelah dijumlahkan per kelompok
    ringkas["rasio_size_persen"] = ((ringkas["total"] / total_size) * 100).round(2)
    ringkas["rasio_jumlah_persen"] = ((ringkas["banyak"] / jumlah_game) * 100).round(2)
    ringkas["total"] = ringkas["total"].round(2)
    ringkas["rata2"] = ringkas["rata2"].round(2)

    ringkas.to_csv(FOLDER_OUTPUT / f"04_grouping_{kat.lower()}.csv", index=False)

# 4b. Pivot Table dua kategori: Medium (baris) x Tahun (kolom)
df_valid_tgl = df.dropna(subset=[KOLOM_TANGGAL]).copy()
df_valid_tgl["tahun"] = df_valid_tgl["tahun"].astype(int)

tabel_pivot = df_valid_tgl.pivot_table(
    index="Medium",
    columns="tahun",
    values=KOLOM_ID,
    aggfunc="count",
    fill_value=0,
)
# Pertumbuhan tahun penuh terakhir pada dataset (2020 ke 2021)
if 2020 in tabel_pivot.columns and 2021 in tabel_pivot.columns:
    tabel_pivot["tumbuh_2020_2021_persen"] = (
        ((tabel_pivot[2021] / tabel_pivot[2020]) - 1) * 100
    ).round(2)

tabel_pivot.reset_index().to_csv(
    FOLDER_OUTPUT / "05_pivot_medium_tahun.csv", index=False
)

# ==============================================================================
# LANGKAH 5: TREN, PERTUMBUHAN, PERINGKAT, DAN PORSI
# ==============================================================================
# 5a. Tabel Tren per Bulan (as_index=False agar siap untuk grafik tren)
per_bulan = (
    df_valid_tgl.groupby("bulan", as_index=False)
    .agg(
        total_size=(KOLOM_NILAI, "sum"),
        jumlah_game_rilis=(KOLOM_ID, "count"),
        rata2_size=(KOLOM_NILAI, "mean"),
    )
    .sort_values("bulan", ascending=True)
    .reset_index(drop=True)
)
per_bulan["total_size"] = per_bulan["total_size"].round(2)
per_bulan["rata2_size"] = per_bulan["rata2_size"].round(2)

max_rilis = per_bulan["jumlah_game_rilis"].max()
max_size_bln = per_bulan["total_size"].max()
per_bulan["status_periode_rilis"] = per_bulan["jumlah_game_rilis"].apply(
    lambda x: "Periode Rilis Tertinggi" if x == max_rilis else "Normal"
)
per_bulan["status_periode_size"] = per_bulan["total_size"].apply(
    lambda x: "Periode Total Size Tertinggi" if x == max_size_bln else "Normal"
)
per_bulan.to_csv(FOLDER_OUTPUT / "06_tren_bulanan.csv", index=False)

# 5b. Pertumbuhan per Tahun menggunakan pct_change()
per_tahun = (
    df_valid_tgl.groupby("tahun", as_index=False)
    .agg(
        jumlah_game_rilis=(KOLOM_ID, "count"),
        total_size=(KOLOM_NILAI, "sum"),
        rata2_size=(KOLOM_NILAI, "mean"),
    )
    .sort_values("tahun", ascending=True)
    .reset_index(drop=True)
)
per_tahun["pertumbuhan_rilis_persen"] = (
    per_tahun["jumlah_game_rilis"].pct_change() * 100
).round(2)
per_tahun["pertumbuhan_size_persen"] = (
    per_tahun["total_size"].pct_change() * 100
).round(2)
per_tahun["total_size"] = per_tahun["total_size"].round(2)
per_tahun["rata2_size"] = per_tahun["rata2_size"].round(2)
per_tahun.to_csv(FOLDER_OUTPUT / "07_pertumbuhan_tahunan.csv", index=False)

# 5c. Peringkat Data Tertinggi (nlargest) & Porsi Kategori (value_counts normalize=True)
top10_game_size = (
    df.dropna(subset=[KOLOM_NILAI])
    .nlargest(10, KOLOM_NILAI)[
        ["ID", "GamePSID", "GameName", "Publisher", "Genre", "Medium", "ReleaseDate", "Size"]
    ]
    .reset_index(drop=True)
)
top10_game_size.insert(0, "peringkat", top10_game_size.index + 1)
top10_game_size["porsi_dari_total_size_persen"] = (
    (top10_game_size["Size"] / total_size) * 100
).round(2)
top10_game_size.to_csv(
    FOLDER_OUTPUT / "08_peringkat_top10_size_game.csv", index=False
)

top5_publisher_size = (
    df.groupby("Publisher")[KOLOM_NILAI]
    .sum()
    .nlargest(5)
    .reset_index()
    .rename(columns={KOLOM_NILAI: "total_size_mb"})
)
top5_publisher_size.insert(0, "peringkat", top5_publisher_size.index + 1)
top5_publisher_size["porsi_size_persen"] = (
    (top5_publisher_size["total_size_mb"] / total_size) * 100
).round(2)
top5_publisher_size["total_size_mb"] = top5_publisher_size["total_size_mb"].round(2)
top5_publisher_size.to_csv(
    FOLDER_OUTPUT / "09_peringkat_top5_publisher_size.csv", index=False
)

porsi_medium = (
    df["Medium"]
    .value_counts(normalize=True)
    .reset_index()
)
porsi_medium.columns = ["Medium", "proporsi"]
porsi_medium["persentase"] = (porsi_medium["proporsi"] * 100).round(2)
porsi_medium["proporsi"] = porsi_medium["proporsi"].round(4)
porsi_medium.to_csv(FOLDER_OUTPUT / "10_porsi_distribusi_medium.csv", index=False)

print(f"\nSelesai! 13 file CSV tersimpan di folder '{FOLDER_OUTPUT}/'.")