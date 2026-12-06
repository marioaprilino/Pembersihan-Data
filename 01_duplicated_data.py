#import library yang dibutuhkan
import pandas as pd
from pathlib import Path

#Membaca Data Dengan Pandas
df = pd.read_csv(Path("Data_Mentah")/"playstation_4_games.csv")

#Karena terdapat kolom ID yang selalu berbeda perintah data duplicated dilakukan pada kolom GamePSID
#Mengecek jumlah data duplicate pada kolom GamePSID
data_duplicate = df["GamePSID"].duplicated().sum()
print(f"jumlah data duplikat = {data_duplicate}")
print()

#Menghapus data duplicate
df = df.drop_duplicates(subset=["GamePSID"]).copy()

#cek data duplicate setelah dihapus
data_duplicate = df["GamePSID"].duplicated().sum()
print(f"jumlah data duplikat setelah dihapus= {data_duplicate}")

#Simpan Hasil
df.to_csv(Path("Data_Perbaikan")/"01_Perbaikan_Data_Duplicate.csv",index=False)