# Dashboard Katalog & Ukuran Game PlayStation 4 (Streamlit)

Project mata kuliah **Data Raya dan Pemrograman**: membersihkan data katalog game PlayStation 4 mentah dari tahap duplikasi hingga perbaikan tipe data, menganalisisnya, lalu menampilkannya sebagai dashboard interaktif dengan Streamlit.

## Cara menjalankan

```bash
# 1. buat dan aktifkan virtual environment
python -m venv .venv
.venv\Scripts\activate      # Windows
source .venv/bin/activate   # macOS / Linux

# 2. pasang library (sekali saja)
pip install -r requirements.txt

# 3. bersihkan data secara berurutan dari mentah sampai siap pakai
python 01_duplicated_data.py
python 02_penulisan.py
python 03_data_type.py

# 4. (opsional) lihat skrip analisis sebelumnya
python analisis.py

# 5. jalankan dashboard -> terbuka di http://localhost:8501
streamlit run app.py
```

> Catatan: pada `analisis.py` lama masih tertulis jalur pembacaan `Data_Perbaikan/Perbaikan_Tipe_Data.csv` (sebelum rename menjadi `03_Perbaikan_Tipe_Data.csv`). File tugas lama tidak ditimpa ulang; rincian penyesuaian terdokumentasi di `catatan/keterangan_revisi.txt`, dan `app.py` langsung membaca `Data_Perbaikan/03_Perbaikan_Tipe_Data.csv`.

## Alur data

| Langkah | Skrip | Output (folder `Data_Perbaikan`) |
| --- | --- | --- |
| 1 | `01_duplicated_data.py` | `01_Perbaikan_Data_Duplicate.csv` |
| 2 | `02_penulisan.py` | `02_Perbaikan_Penulisan.csv` |
| 3 | `03_data_type.py` | `03_Perbaikan_Tipe_Data.csv` |

`app.py` membaca `Data_Perbaikan/03_Perbaikan_Tipe_Data.csv` dan menyediakan sakelar opsional di sidebar untuk koreksi 4 baris *outlier* kolom `Size` (>100.000 MB ÷ 1.024) tanpa mengubah file CSV asli.

## Struktur folder

```text
Pembersihan-Data/
├── Data_Mentah/            data mentah katalog game PS4 (CSV & XLSX)
├── Data_Perbaikan/         hasil tiap langkah pembersihan (01–03)
├── hasil_analisis/         13 file CSV keluaran analisis eksploratif
├── playstation_4_games/    berkas cek kesehatan data awal
├── catatan/                laporan Word studi kasus, keterangan revisi & bukti screenshot
├── 01_duplicated_data.py   skrip pembersihan duplikasi data
├── 02_penulisan.py         skrip standardisasi penulisan
├── 03_data_type.py         skrip perbaikan tipe data
├── analisis.py             skrip analisis eksploratif
├── app.py                  dashboard interaktif Streamlit
├── requirements.txt        daftar library Python
└── README.md               panduan menjalankan dan struktur proyek
```