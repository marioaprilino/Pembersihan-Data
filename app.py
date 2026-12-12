from pathlib import Path

import pandas as pd
import plotly.express as px
import streamlit as st

st.set_page_config(
    page_title="Dashboard Katalog Game PS4",
    page_icon="🎮",
    layout="wide",
)

WARNA_UTAMA = "#2E6FD8"
WARNA_AKSEN = "#1B9E77"
KOLOM_KATEGORI = ["Medium", "Genre", "Publisher", "Developer"]


def format_angka(nilai, desimal=0):
    teks = f"{nilai:,.{desimal}f}"
    return teks.replace(",", "_").replace(".", ",").replace("_", ".")


def rapikan_grafik(fig):
    fig.update_layout(
        template="plotly_white",
        separators=",.",
        margin=dict(l=10, r=10, t=50, b=10),
        legend_title_text="",
        hoverlabel=dict(font_size=13),
    )
    return fig


@st.cache_data
def load_data():
    path = Path(__file__).parent / "Data_Perbaikan" / "03_Perbaikan_Tipe_Data.csv"
    df = pd.read_csv(
        path,
        sep=",",
        parse_dates=["ReleaseDate"],
        dtype={"ReleaseYear": "Int64"},
    )
    df["Size"] = pd.to_numeric(df["Size"], errors="coerce")
    for col in KOLOM_KATEGORI + ["GameName"]:
        df[col] = df[col].fillna("Tidak Diketahui").astype(str).str.strip()
    df["tahun"] = df["ReleaseDate"].dt.year.astype("Int64")
    df["bulan"] = df["ReleaseDate"].dt.to_period("M").dt.to_timestamp()
    return df


df_asli = load_data()

# ---------- SIDEBAR FILTER ----------
st.sidebar.header("🔎 Filter Data")

koreksi_satuan = st.sidebar.toggle(
    "Koreksi 4 outlier Size (>100.000 MB ÷ 1.024)",
    value=False,
    help=(
        "Aktifkan untuk membagi 1.024 pada 4 baris terindikasi satuan KB "
        "(total turun dari 39.918.306,60 MB menjadi 37.109.148,60 MB)."
    ),
)

df = df_asli.copy()
if koreksi_satuan:
    mask_outlier = df["Size"] > 100_000
    df.loc[mask_outlier, "Size"] = df.loc[mask_outlier, "Size"] / 1024

tgl_min = df["ReleaseDate"].min().date()
tgl_max = df["ReleaseDate"].max().date()
rentang = st.sidebar.date_input(
    "Rentang tanggal rilis",
    value=(tgl_min, tgl_max),
    min_value=tgl_min,
    max_value=tgl_max,
)
if isinstance(rentang, (list, tuple)) and len(rentang) == 2:
    tgl_awal, tgl_akhir = rentang
else:
    st.sidebar.info("Pilih juga tanggal akhir.")
    tgl_awal, tgl_akhir = tgl_min, tgl_max

sertakan_tanpa_tgl = st.sidebar.checkbox(
    "Sertakan game tanpa tanggal rilis",
    value=True,
)

semua_medium = sorted(df["Medium"].unique())
pilih_medium = st.sidebar.multiselect("Medium", semua_medium, default=semua_medium)

pilih_genre = st.sidebar.multiselect(
    "Genre (kosong = semua)",
    sorted(df["Genre"].unique()),
    default=[],
)
pilih_publisher = st.sidebar.multiselect(
    "Publisher (kosong = semua)",
    sorted(df["Publisher"].unique()),
    default=[],
)

st.sidebar.caption("Sumber: Data_Perbaikan/03_Perbaikan_Tipe_Data.csv")

# ---------- PENERAPAN FILTER ----------
kondisi_tgl = df["ReleaseDate"].between(pd.Timestamp(tgl_awal), pd.Timestamp(tgl_akhir))
if sertakan_tanpa_tgl:
    kondisi_tgl = kondisi_tgl | df["ReleaseDate"].isna()

mask = kondisi_tgl & df["Medium"].isin(pilih_medium)
if pilih_genre:
    mask &= df["Genre"].isin(pilih_genre)
if pilih_publisher:
    mask &= df["Publisher"].isin(pilih_publisher)

df_filter = df[mask].copy()
if df_filter.empty:
    st.warning("Tidak ada data untuk kombinasi filter ini. Silakan ubah filter di sidebar.")
    st.stop()

# ---------- JUDUL & KPI ----------
st.title("🎮 Dashboard Katalog & Ukuran Game PlayStation 4")
mode_teks = (
    "Koreksi satuan aktif (÷ 1.024)"
    if koreksi_satuan
    else "Data asli 03_Perbaikan_Tipe_Data.csv"
)
st.caption(
    f"Periode {tgl_awal:%d-%m-%Y} s.d. {tgl_akhir:%d-%m-%Y} · "
    f"{format_angka(len(df_filter))} dari {format_angka(len(df))} game ditampilkan · {mode_teks}"
)

jumlah_game = df_filter["GamePSID"].nunique()
jumlah_publisher = df_filter.loc[df_filter["Publisher"] != "Tidak Diketahui", "Publisher"].nunique()
jumlah_developer = df_filter.loc[df_filter["Developer"] != "Tidak Diketahui", "Developer"].nunique()
total_size = df_filter["Size"].sum()
rata2_size = df_filter["Size"].mean()
jumlah_digital = df_filter.loc[df_filter["Medium"] == "Digital Only", "GamePSID"].nunique()
rasio_digital = (jumlah_digital / jumlah_game * 100) if jumlah_game else 0.0

b1 = st.columns(3)
b1[0].metric("Judul Game", format_angka(jumlah_game))
b1[1].metric("Publisher", format_angka(jumlah_publisher))
b1[2].metric("Developer", format_angka(jumlah_developer))

b2 = st.columns(3)
b2[0].metric("Total Ukuran (MB)", format_angka(total_size, 2))
b2[1].metric("Rata-rata Ukuran", f"{format_angka(rata2_size, 2)} MB" if pd.notna(rata2_size) else "-")
b2[2].metric("Rasio Digital Only", f"{format_angka(rasio_digital, 2)}%")

st.divider()

# ---------- TAB VISUALISASI ----------
tab1, tab2, tab3, tab4 = st.tabs(
    ["📈 Distribusi & Tren", "🏆 Peringkat Ukuran", "🏢 Publisher & Metadata", "📄 Data"]
)

with tab1:
    df_tgl = df_filter.dropna(subset=["ReleaseDate"]).copy()
    if df_tgl.empty:
        st.info("Tidak ada baris bertanggal rilis pada filter saat ini.")
    else:
        df_tgl["tahun_int"] = df_tgl["tahun"].astype(int)
        pivot_medium = pd.pivot_table(
            df_tgl,
            index="Medium",
            columns="tahun_int",
            values="GamePSID",
            aggfunc="count",
            fill_value=0,
        )
        fig_pivot = px.imshow(
            pivot_medium,
            text_auto=True,
            aspect="auto",
            color_continuous_scale="Blues",
            title="Bagaimana pergeseran jumlah rilis tiap Medium per tahun?",
            labels={"x": "Tahun Rilis", "y": "Medium", "color": "Jumlah Game"},
        )
        st.plotly_chart(rapikan_grafik(fig_pivot))

        kiri, kanan = st.columns(2)
        with kiri:
            per_bulan = (
                df_tgl.groupby("bulan", as_index=False)
                .agg(jumlah_rilis=("GamePSID", "count"), total_size=("Size", "sum"))
                .sort_values("bulan")
            )
            fig_bulan = px.line(
                per_bulan,
                x="bulan",
                y="jumlah_rilis",
                markers=True,
                title="Kapan puncak rilis game bulanan terjadi?",
                labels={"bulan": "Bulan Rilis", "jumlah_rilis": "Jumlah Game"},
                color_discrete_sequence=[WARNA_UTAMA],
            )
            st.plotly_chart(rapikan_grafik(fig_bulan))

        with kanan:
            per_tahun = (
                df_tgl.groupby("tahun_int", as_index=False)
                .agg(jumlah_rilis=("GamePSID", "count"), total_size=("Size", "sum"))
                .sort_values("tahun_int")
            )
            per_tahun["yoy_persen"] = (per_tahun["jumlah_rilis"].pct_change() * 100).round(2)
            fig_yoy = px.bar(
                per_tahun,
                x="tahun_int",
                y="yoy_persen",
                text_auto=".1f",
                title="Berapa pertumbuhan rilis tahunan (YoY, %)?",
                labels={"tahun_int": "Tahun", "yoy_persen": "Pertumbuhan YoY (%)"},
                color_discrete_sequence=[WARNA_AKSEN],
            )
            st.plotly_chart(rapikan_grafik(fig_yoy))

with tab2:
    kiri, kanan = st.columns(2)
    with kiri:
        n_top = st.slider("Tampilkan berapa game terbesar?", 5, 20, 10)
        top_game = (
            df_filter.dropna(subset=["Size"])
            .nlargest(n_top, "Size")
            .sort_values("Size")
        )
        fig_top_game = px.bar(
            top_game,
            x="Size",
            y="GameName",
            color="Medium",
            orientation="h",
            title=f"Game mana saja dalam Top {n_top} ukuran file (MB)?",
            labels={"Size": "Ukuran (MB)", "GameName": ""},
        )
        st.plotly_chart(rapikan_grafik(fig_top_game))

    with kanan:
        porsi_medium = (
            df_filter.groupby("Medium", as_index=False)["GamePSID"]
            .nunique()
            .rename(columns={"GamePSID": "jumlah_game"})
        )
        fig_donut = px.pie(
            porsi_medium,
            names="Medium",
            values="jumlah_game",
            hole=0.5,
            title="Seberapa dominan porsi distribusi Digital Only?",
        )
        st.plotly_chart(rapikan_grafik(fig_donut))

with tab3:
    kiri, kanan = st.columns(2)
    with kiri:
        top_pub = (
            df_filter.groupby("Publisher", as_index=False)["Size"]
            .sum()
            .nlargest(5, "Size")
            .sort_values("Size")
        )
        fig_pub = px.bar(
            top_pub,
            x="Size",
            y="Publisher",
            orientation="h",
            title="5 Publisher mana yang menyumbang total ukuran terbesar?",
            labels={"Size": "Total Ukuran (MB)", "Publisher": ""},
            color_discrete_sequence=[WARNA_UTAMA],
        )
        st.plotly_chart(rapikan_grafik(fig_pub))

    with kanan:
        df_meta = df_filter.assign(
            status_tanggal=df_filter["ReleaseDate"].notna().map(
                {True: "Tanggal Terisi", False: "Tanggal Kosong"}
            )
        )
        pivot_meta = pd.pivot_table(
            df_meta,
            index="Medium",
            columns="status_tanggal",
            values="GamePSID",
            aggfunc="count",
            fill_value=0,
        )
        fig_meta = px.imshow(
            pivot_meta,
            text_auto=True,
            aspect="auto",
            color_continuous_scale="Oranges",
            title="Di kategori Medium mana metadata tanggal paling banyak kosong?",
            labels={"x": "Status Tanggal Rilis", "y": "Medium", "color": "Jumlah Game"},
        )
        st.plotly_chart(rapikan_grafik(fig_meta))

with tab4:
    st.subheader("Dataset Bersih (sesuai filter)")
    kolom_tampil = [
        "ID", "GamePSID", "GameName", "Publisher", "Developer",
        "Genre", "Medium", "ReleaseYear", "ReleaseDate", "Size",
    ]
    st.dataframe(
        df_filter[kolom_tampil].sort_values("ReleaseDate", ascending=False, na_position="last"),
        hide_index=True,
        column_config={"ReleaseDate": st.column_config.DateColumn("ReleaseDate", format="DD-MM-YYYY")},
    )
    csv_bytes = df_filter.to_csv(index=False).encode("utf-8")
    st.download_button(
        "⬇️ Unduh data terfilter (CSV)",
        data=csv_bytes,
        file_name="ps4_games_terfilter.csv",
        mime="text/csv",
    )

# ---------- INSIGHT OTOMATIS ----------
st.divider()
st.subheader("💡 Insight Singkat")
medium_dominan = df_filter.groupby("Medium")["GamePSID"].nunique().idxmax()
pub_terbesar = df_filter.groupby("Publisher")["Size"].sum().idxmax()
st.markdown(
    f"""
- Distribusi dengan jumlah judul terbanyak pada filter aktif: **{medium_dominan}**.
- Publisher dengan akumulasi ukuran file terbesar: **{pub_terbesar}**.
"""
)