from pathlib import Path
import base64
import gzip

import pandas as pd

SINI = Path(__file__).parent
SUMBER = SINI.parent.parent / "data_dashboard.xlsx"
DEMOGRAFI = ["asal", "universitas", "jenis_kelamin", "jenjang", "angkatan_perkiraan", "fakultas"]

buku = pd.read_excel(SUMBER, sheet_name=["pendaftar", "peserta", "sumber_info"])

pendaftar = buku["pendaftar"].copy()
pendaftar["id"] = range(1, len(pendaftar) + 1)
peserta = buku["peserta"].copy()
peserta["id"] = range(1, len(peserta) + 1)
sumber = buku["sumber_info"].merge(pendaftar[["baris_excel", "id"]], on="baris_excel", validate="many_to_one")

pendaftar[["id", *DEMOGRAFI, "tanggal", "jam"]].to_csv(SINI / "data/pendaftar.csv", index=False)
peserta[["id", *DEMOGRAFI]].to_csv(SINI / "data/peserta.csv", index=False)
sumber[["id", "sumber"]].drop_duplicates().to_csv(SINI / "data/sumber_info.csv", index=False)

RAHASIA = SINI.parent.parent / "rahasia_streamlit.toml"
baris = [f'{n} = "{base64.b64encode(gzip.compress((SINI / f"data/{n}.csv").read_bytes(), mtime=0)).decode()}"'
         for n in ("pendaftar", "peserta", "sumber_info")]
RAHASIA.write_text("[data]\n" + "\n".join(baris) + "\n", encoding="utf-8")
print(len(pendaftar), len(peserta), sumber["id"].nunique())
