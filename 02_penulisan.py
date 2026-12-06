#import library yang dibutuhkan
import pandas as pd
from pathlib import Path

#Membaca Data Dengan Pandas
df = pd.read_csv(Path("Data_Perbaikan")/"01_Perbaikan_Data_Duplicate.csv")

#Mengecek Penulisan Pada Kolom "Medium"
penulisan_medium = df["Medium"].value_counts()
print(f"Penulisan Pada kolom 'Medium' : \n{penulisan_medium}")
print()

#Menghapus spasi dan mengubah menjadi huruf kapital tiap awal kata
df["Medium"] = df["Medium"].str.strip().str.title()

#Mengecek Penulisan Pada Kolom "Medium" setelah diperbaiki
setelah_perbaikan = df["Medium"].value_counts()
print(f"Penulisan Pada kolom 'Medium' setelah perbaikan : \n{setelah_perbaikan}")

#Simpan Hasil
df.to_csv(Path("Data_Perbaikan")/"02_Perbaikan_Penulisan.csv",index=False)