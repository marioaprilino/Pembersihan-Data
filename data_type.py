#import library yang dibutuhkan
import pandas as pd
from pathlib import Path

#Membaca Data Dengan Pandas
df = pd.read_csv(Path("Data_Perbaikan")/"Perbaikan_Penulisan.csv")

#Cek tipe data 
cek_tipe_data = df[["ReleaseYear", "ReleaseDate", "is_Digital_game", "is_Physical_game"]].dtypes
print(f"Jenis tipe data : \n{cek_tipe_data}")
print()

#Ubah tipe data pada kolom 'ReleaseYear' agar menjadi interger
df["ReleaseYear"] = df["ReleaseYear"].astype("Int64")
df["ReleaseDate"] = pd.to_datetime(df["ReleaseDate"])
df["is_Digital_game"] = df["is_Digital_game"].astype(bool)
df["is_Physical_game"] = df["is_Physical_game"].astype(bool)

#cek perubahan
cek_tipe_data = df[["ReleaseYear", "ReleaseDate", "is_Digital_game", "is_Physical_game"]].dtypes
print(f"Jenis tipe data setelah diubah: \n{cek_tipe_data}")
print()

#Simpan Hasil
df.to_csv(Path("Data_Perbaikan")/"Perbaikan_Tipe_Data.csv",index=False)