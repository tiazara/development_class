import pandas as pd

UGM = "Universitas Gadjah Mada"
SEMUA = "Semua"
LABEL_SEMESTER = {"2021": "2021 (semester 9)", "2022": "2022 (semester 7)",
                  "2023": "2023 (semester 5)", "2024": "2024 (semester 3)"}
SEMESTER = list(LABEL_SEMESTER.values())
URUT = {"jenjang": ["Vokasi", "S1", "S2", "Profesi", "Alumni"], "semester": [*SEMESTER, "Alumni", "Tidak diketahui"]}
JAM = [f"{j}–{j + 3}" for j in range(0, 24, 3)]
WAKTU = ["dini hari", "dini hari", "pagi hari", "pagi hari", "siang hari", "sore hari", "malam hari", "malam hari"]
HARI = pd.date_range("2025-06-11", "2025-07-20")


def tgl(t):
    return f"{t.day} {'Juni' if t.month == 6 else 'Juli'}"


LABEL_HARI = [tgl(t) for t in HARI]
AKHIR, LIMA_AKHIR = LABEL_HARI[-1], LABEL_HARI[-5:]


def siapkan(df):
    df = df.rename(columns={"jenis_kelamin": "jk"})
    df["semester"] = df.pop("angkatan_perkiraan").astype(str).replace(LABEL_SEMESTER)
    if "tanggal" in df:
        df["hari"] = pd.to_datetime(df.pop("tanggal")).map(tgl)
        df["jam"] = (df["jam"] // 3).map(dict(enumerate(JAM)))
    return df


def saring(df, filter_, sumber=None, kecuali=None):
    for dim, nilai in filter_.items():
        if nilai in (None, SEMUA) or dim == kecuali:
            continue
        if dim == "universitas":
            if nilai in ("UGM", "Luar UGM"):
                df = df[(df["asal"] == "UGM") == (nilai == "UGM")]
            else:
                df = df[df["universitas"] == nilai]
        elif dim == "sumber":
            df = df[df["id"].isin(sumber.loc[sumber["sumber"] == nilai, "id"])]
        else:
            df = df[df[dim] == nilai]
    return df


def persen(bagian, total):
    if not total:
        return "0%"
    p = 100 * bagian / total
    if 0 < p < 1:
        return "<1%"
    if 99 < p < 100:
        return ">99%"
    return f"{int(p + 0.5)}%"


def jumlah(seri, urut=None, lengkap=False):
    v = seri.value_counts()
    if urut:
        v = v.reindex(urut, fill_value=0) if lengkap else v.reindex([u for u in urut if u in v.index])
    return [[str(k), int(n)] for k, n in v.items()]


def puncak(data):
    maks = max((n for _, n in data), default=0)
    return ([k for k, n in data if n == maks], maks) if maks else ([], 0)


def pendek(label):
    return label.split(" (")[0]


def judul_teratas(data, total, awalan="", nama=pendek):
    atas, k = puncak(data)
    if not atas:
        return "Tidak ada data"
    if k == total:
        return f"Semua {awalan}{nama(atas[0])}" if len(atas) == 1 else "Terbagi merata"
    if len(atas) == 1:
        return f"Paling banyak {awalan}{nama(atas[0])}" if awalan else f"{nama(atas[0])} paling banyak"
    return f"{nama(atas[0])} dan {nama(atas[1])} sama banyak" if len(atas) == 2 else "Tidak ada yang paling menonjol"


def kalimat_teratas(data, total, sebutan, awalan=""):
    urut = sorted((d for d in data if d[1]), key=lambda d: -d[1])
    if not urut:
        return "Tidak ada data untuk pilihan ini."
    teks = f"{awalan}{urut[0][0]} berjumlah {urut[0][1]} dari {total} {sebutan} ({persen(urut[0][1], total)})"
    if len(urut) > 1:
        hubung = "sama dengan" if urut[1][1] == urut[0][1] else "disusul"
        teks += f", {hubung} {awalan.lower()}{urut[1][0]} dengan {urut[1][1]} orang"
    return teks + "."


JUDUL = {"hari": "Jumlah pendaftar per hari", "jam": "Jam mendaftar", "jk": "Jenis kelamin", "universitas": "Asal universitas",
         "jenjang": "Jenjang pendidikan", "semester": "Tahun angkatan", "sumber": "Sumber informasi",
         "fakultas": "Bidang/fakultas"}


def kartu_dim(jenis, dim, df, filter_, sebutan, inti, temuan, data, **lain):
    return {"jenis": jenis, "dim": dim, "judul": JUDUL[dim], "inti": inti, "temuan": temuan, "data": data, "total": len(df),
            "pilih": None if filter_.get(dim) in (None, SEMUA) else filter_[dim], "sebutan": sebutan, **lain}


def kartu_umum(semua, filter_, sebutan, sumber=None, lebar_kampus=118):
    def tanpa(dim):
        return saring(semua, filter_, sumber, kecuali=dim)

    d = tanpa("jk")
    data = jumlah(d["jk"])
    atas, k = puncak(data)
    judul = ("Tidak ada data" if not atas else "Jumlahnya seimbang" if len(atas) > 1
             else f"Semua {atas[0].lower()}" if k == len(d) else f"{atas[0]} lebih banyak")
    jk = kartu_dim("donat", "jk", d, filter_, sebutan, judul, kalimat_teratas(data, len(d), sebutan), data)

    d = tanpa("universitas")
    luar = d[d["asal"] != "UGM"]
    u, n = len(d) - len(luar), len(d)
    judul = ("Tidak ada data" if not n else "Semua dari UGM" if u == n else "Semua dari luar UGM" if not u
             else "Sebagian besar dari UGM" if u > n / 2 else "UGM bukan mayoritas")
    data_luar = jumlah(luar["universitas"])
    temuan = f"Sebanyak {u} dari {n} {sebutan} ({persen(u, n)}) berasal dari UGM."
    if data_luar:
        atas, k = puncak(data_luar)
        temuan += (f" Dari luar UGM, yang terbanyak {atas[0]} dengan {k} orang." if len(atas) == 1
                   else " Tidak ada satu kampus luar UGM yang paling menonjol.")
    asal = kartu_dim("asal", "universitas", d, filter_, sebutan, judul, temuan, data_luar, ugm=u, lebar=lebar_kampus)

    d = tanpa("jenjang")
    data = jumlah(d["jenjang"], URUT["jenjang"])
    jenjang = kartu_dim("kolom", "jenjang", d, filter_, sebutan, judul_teratas(data, len(d)),
                        kalimat_teratas(data, len(d), sebutan), data, persen=True)

    d = tanpa("semester")
    data = jumlah(d["semester"], URUT["semester"])
    tahu = [x for x in data if x[0] in SEMESTER]
    judul = judul_teratas(tahu, len(d), nama=lambda x: f"angkatan {pendek(x)}") if tahu else "Tahun angkatan tidak diketahui"
    semester = kartu_dim("batang", "semester", d, filter_, sebutan, judul[0].upper() + judul[1:],
                         (kalimat_teratas(tahu, len(d), sebutan, "Angkatan ") if tahu else "Tidak ada angka semester pada pilihan ini.")
                         + " Tahun angkatan diperkirakan dari semester, karena data asli tidak mencatatnya.",
                         data, lebar=122, puncak=puncak(tahu)[0], catatan="Perkiraan dari semester, bukan data asli")
    return {"jk": jk, "asal": asal, "jenjang": jenjang, "semester": semester}


def halaman_pendaftar(semua, sumber, filter_):
    seb = "pendaftar"
    df = saring(semua, filter_, sumber)
    n = len(df)
    k = kartu_umum(semua, filter_, seb, sumber)

    d = saring(semua, filter_, sumber, kecuali="hari")
    data = jumlah(d["hari"], LABEL_HARI, lengkap=True)
    lima = int(d["hari"].isin(LIMA_AKHIR).sum())
    akhir = int((d["hari"] == AKHIR).sum())
    porsi = lima / len(d) if len(d) else 0
    judul = ("Tidak ada data" if not len(d) else "Tidak ada yang mendaftar di lima hari terakhir" if not lima
             else f"{'Separuh' if 0.48 <= porsi <= 0.52 else 'Semua' if porsi == 1 else persen(lima, len(d))}"
                  " pendaftar masuk di lima hari terakhir")
    hari = kartu_dim("garis", "hari", d, filter_, seb, judul,
                     f"Sebanyak {lima} dari {len(d)} orang ({persen(lima, len(d))}) mendaftar pada 16–20 Juli. "
                     f"Hari terakhir saja menyumbang {akhir} orang ({persen(akhir, len(d))}).", data,
                     tanda=["11 Juni", "20 Juni", "1 Juli", "10 Juli", AKHIR])

    d = saring(semua, filter_, sumber, kecuali="jam")
    data = jumlah(d["jam"], JAM, lengkap=True)
    atas, m = puncak(data)
    waktu = {WAKTU[JAM.index(a)] for a in atas}
    judul = "Tidak ada data" if not atas else f"Paling ramai {waktu.pop()}" if len(waktu) == 1 else "Jam mendaftar tersebar"

    def rentang(a):
        j = JAM.index(a) * 3
        return f"{j:02d}.00–{j + 2:02d}.59"

    temuan = "Tidak ada data untuk pilihan ini."
    if atas:
        temuan = f"Pukul {' dan '.join(rentang(a) for a in atas)} menjadi waktu paling ramai, dengan {m} orang ({persen(m, len(d))})" \
                 + (" di tiap rentang." if len(atas) > 1 else ".")
        biasa = d[d["hari"] != AKHIR]
        atas2, m2 = puncak(jumlah(biasa["jam"], JAM, lengkap=True))
        if len(atas2) == 1 and len(biasa) < len(d):
            temuan += f" Tanpa hari terakhir, yang paling ramai adalah pukul {rentang(atas2[0])} ({m2} orang)."
    jam = kartu_dim("kolom", "jam", d, filter_, seb, judul, temuan, data)

    d = saring(semua, filter_, sumber, kecuali="sumber")
    data = jumlah(sumber.loc[sumber["id"].isin(d["id"]), "sumber"])
    sumber_info = kartu_dim("batang", "sumber", d, filter_, seb,
                            judul_teratas(data, len(d), "tahu dari ") if len(puncak(data)[0]) == 1 else judul_teratas(data, -1),
                            kalimat_teratas(data, len(d), seb) + " Satu orang boleh memilih lebih dari satu sumber.",
                            data, lebar=104, gulir="sumber")

    atas, m = puncak(jumlah(df["jam"], JAM, lengkap=True))
    ramai = rentang(atas[0]) if len(atas) == 1 else "–"
    return {
        "kpi": [[str(n), seb if n == len(semua) else f"dari {len(semua)} {seb}"],
                [persen((df["asal"] == "UGM").sum(), n), "berasal dari UGM"],
                [str(int((df["hari"] == AKHIR).sum())), "mendaftar di hari terakhir"],
                [ramai, f"waktu paling ramai ({persen(m, n)})" if len(atas) == 1 else "tidak ada satu waktu paling ramai"]],
        "baris": [{"kolom": "2fr 1.3fr .8fr", "kartu": [hari, jam, k["jk"]]},
                  {"kolom": "1.15fr .95fr 1.15fr 1.15fr", "kartu": [k["asal"], k["jenjang"], k["semester"], sumber_info]}],
    }


def halaman_peserta(semua, filter_):
    seb = "peserta"
    df = saring(semua, filter_)
    n = len(df)
    k = kartu_umum(semua, filter_, seb, lebar_kampus=210)

    d = saring(semua, filter_, kecuali="fakultas")
    data = jumlah(d["fakultas"])
    luar = int((d["asal"] != "UGM").sum())
    fakultas = kartu_dim("batang", "fakultas", d, filter_, seb, judul_teratas(data, len(d)),
                         kalimat_teratas(data, len(d), seb)
                         + (f" Nama bidang mengikuti pilihan fakultas UGM, termasuk untuk {luar} peserta luar UGM." if luar else ""),
                         data, lebar=190, gulir="bidang")

    def sem(x):
        atas, _ = puncak([y for y in jumlah(x["semester"], URUT["semester"]) if y[0] in SEMESTER])
        return pendek(atas[0]) if len(atas) == 1 else "–"

    ramai = sem(df)
    porsi = int((df["semester"].map(pendek) == ramai).sum())

    return {
        "kpi": [[str(n), seb if n == len(semua) else f"dari {len(semua)} {seb}"],
                [persen((df["asal"] == "UGM").sum(), n), "berasal dari UGM"],
                [persen((df["jenjang"] == "S1").sum(), n), "berjenjang S1"],
                [ramai, f"perkiraan angkatan terbanyak ({persen(porsi, n)})" if porsi else "tidak ada satu angkatan terbanyak"]],
        "baris": [{"kolom": "1.2fr 1fr", "kartu": [fakultas, k["semester"]]},
                  {"kolom": "1.4fr 1fr .8fr", "kartu": [k["asal"], k["jenjang"], k["jk"]]}],
    }
