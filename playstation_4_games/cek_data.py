import pandas as pd

df = pd.read_csv("playstation_4_games.csv", sep=",")

# cek kesehatan data
df.info()
print(df.isna().sum())

# cek duplikat
print("jumlah data duplikat", df["GamePSID"].duplicated().sum())

# cek penulisan
print(df["Medium"].value_counts())

# cek kolom angka
print(df[["ReleaseYear", "Size"]].describe())

# hapus duplikat
df = df.drop_duplicates(subset=["GamePSID"]).copy()

# perbaiki tipe data
df["ReleaseDate"] = pd.to_datetime(df["ReleaseDate"])
df["ReleaseYear"] = df["ReleaseYear"].astype("Int64")
df["is_Digital_game"] = df["is_Digital_game"].astype(bool)
df["is_Physical_game"] = df["is_Physical_game"].astype(bool)

# perbaiki penulisan
df["Medium"] = df["Medium"].str.strip().str.title()

df.info()
print(df["Medium"].value_counts())