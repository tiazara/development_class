import base64
import gzip
import io
from pathlib import Path

import pandas as pd
import streamlit as st

import hitung_statistik as h

SINI = Path(__file__).parent
FILTER = {"universitas": "Universitas", "jenjang": "Jenjang", "jk": "Jenis kelamin", "semester": "Tahun angkatan"}
KLIK = {"fakultas": "Bidang", "sumber": "Sumber", "jam": "Jam", "hari": "Tanggal"}

MIN_ORANG = 5

_GRAFIK = st.components.v2.component(
    "grafik_gik",
    html='<div class="papan"></div>\n<dialog><h3></h3><p></p><button type="button">Tutup</button></dialog>',
    css=(SINI / "komponen/grafik.css").read_text(encoding="utf-8"),
    js=(SINI / "komponen/grafik.js").read_text(encoding="utf-8"),
)


@st.cache_data
def _baca(nama):
    berkas = SINI / "data" / f"{nama}.csv"
    sumber = berkas if berkas.exists() else io.BytesIO(gzip.decompress(base64.b64decode(st.secrets["data"][nama])))
    return pd.read_csv(sumber, dtype={"angkatan_perkiraan": str})


def muat(nama):
    df = _baca(nama)
    return h.siapkan(df) if "angkatan_perkiraan" in df else df


def _kunci(hal, dim):
    return f"{hal}_{dim}"


def ingat_filter():
    for hal in ("pendaftar", "peserta"):
        for dim in FILTER:
            k = _kunci(hal, dim)
            st.session_state[k] = st.session_state.get(k, h.SEMUA)
        for dim in KLIK:
            st.session_state.setdefault(_kunci(hal, dim), None)


def _hapus(hal):
    for dim in FILTER:
        st.session_state[_kunci(hal, dim)] = h.SEMUA
    for dim in KLIK:
        st.session_state[_kunci(hal, dim)] = None


def _lepas(k):
    st.session_state[k] = None


def panel_filter(hal, semua):
    pilihan = {
        "universitas": ["UGM", "Luar UGM", *sorted(set(semua["universitas"]) - {h.UGM})],
        "jenjang": [x for x in h.URUT["jenjang"] if x in set(semua["jenjang"])],
        "jk": sorted(set(semua["jk"])),
        "semester": [x for x in h.URUT["semester"] if x in set(semua["semester"])],
    }
    with st.sidebar:
        for dim, label in FILTER.items():
            st.selectbox(label, [h.SEMUA, *pilihan[dim]], key=_kunci(hal, dim))
        st.button("Hapus filter", on_click=_hapus, args=(hal,), key=f"{hal}_reset", width="stretch",
                  icon=":material/filter_alt_off:")
        aktif = {dim: st.session_state[_kunci(hal, dim)] for dim in KLIK if st.session_state[_kunci(hal, dim)]}
        for dim, nilai in aktif.items():
            st.button(f"{KLIK[dim]}: {nilai}", on_click=_lepas, args=(_kunci(hal, dim),), key=f"{hal}_lepas_{dim}",
                      width="stretch", icon=":material/close:", help="Hapus filter ini")
        if not aktif:
            st.caption("Klik bagian grafik untuk menerapkan filter.")
    return {dim: st.session_state[_kunci(hal, dim)] for dim in [*FILTER, *KLIK]}


def jaga_privasi(jumlah):
    if 0 < jumlah < MIN_ORANG:
        with st.container(key="privasi"):
            st.info(f"Rincian tidak ditampilkan karena pilihan ini mencakup kurang dari {MIN_ORANG} orang. Pembatasan ini diterapkan untuk menjaga privasi. "
                    "Silakan ubah atau hapus filter pada panel kiri.", icon=":material/lock:")
        st.stop()


def gambar(hal, isi):
    kunci = f"grafik_{hal}"

    def saat_klik():
        k = st.session_state[kunci].klik
        if not k or k["dim"] not in {**FILTER, **KLIK}:
            return
        s = _kunci(hal, k["dim"])
        kosong = h.SEMUA if k["dim"] in FILTER else None
        st.session_state[s] = kosong if st.session_state[s] == k["nilai"] else k["nilai"]

    _GRAFIK(key=kunci, data=isi, on_klik_change=saat_klik)


@st.dialog("Tentang data", width="large")
def tentang(hal, isi, catatan):
    a, b = st.tabs(["Catatan", "Tabel angka"])
    a.markdown(catatan)
    judul = {"jk": "Jenis kelamin", "universitas": "Kampus luar UGM", "hari": "Tanggal", "jam": "Jam", "sumber": "Sumber informasi",
             "jenjang": "Jenjang", "semester": "Tahun angkatan", "fakultas": "Bidang/fakultas"}
    tabel = {judul[k["dim"]]: k for r in isi["baris"] for k in r["kartu"]}
    with b:
        pilih = st.selectbox("Pilih tabel", list(tabel), key=f"{hal}_tabel")
        k = tabel[pilih]
        total = k["total"] - k.get("ugm", 0)
        st.dataframe(pd.DataFrame([[a, n, h.persen(n, total)] for a, n in k["data"]], columns=[pilih, "Jumlah orang", "Persentase"]),
                     hide_index=True, height=320)


def tombol_tentang(hal, isi, catatan):
    if st.sidebar.button("Tentang data", key=f"{hal}_tentang", type="tertiary", icon=":material/info:"):
        tentang(hal, isi, catatan)
