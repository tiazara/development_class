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


def gabung(daftar, hubung="dan"):
    return daftar[0] if len(daftar) == 1 else f"{', '.join(daftar[:-1])}{',' if len(daftar) > 2 else ''} {hubung} {daftar[-1]}"


FRASA = {
    "jk": lambda x: f"adalah {x.lower()}",
    "jenjang": lambda x: "merupakan alumni" if x == "Alumni" else f"berjenjang {x}",
    "semester": lambda x: f"berasal dari angkatan {x}",
    "fakultas": lambda x: f"berasal dari {x}",
    "sumber": lambda x: f"memperoleh informasi dari {NAMA_SUMBER.get(x, x)}",
}
NAMA_SUMBER = {"Teman": "teman", "Media sosial lain": "media sosial lain", "Lainnya": "sumber lainnya",
               "Sosialisasi atau Career Days": "sosialisasi atau Career Days",
               "Grup atau saluran WhatsApp": "grup atau saluran WhatsApp"}


def gabung_label(dim, label):
    return gabung([sebut(dim, a) for a in label], "serta" if dim == "fakultas" else "dan")


def sebut(dim, label):
    if dim == "semester":
        return f"angkatan {label}"
    if dim == "jk" or label == "Alumni":
        return label.lower()
    return NAMA_SUMBER.get(label, label) if dim == "sumber" else label


def judul_teratas(dim, data, total, sebutan):
    atas, k = puncak(data)
    if not atas:
        return "Data tidak tersedia"
    if len(atas) == 1:
        frasa = FRASA[dim](pendek(atas[0]))
        if k == total:
            return f"Seluruh {sebutan} {frasa}"
        return f"Mayoritas {sebutan} {frasa}" if k > total / 2 else f"{sebutan.capitalize()} terbanyak {frasa}"
    if len(atas) == 2:
        return f"Jumlah {sebutan} dari kategori {gabung_label(dim, [pendek(a) for a in atas])} sama besar"
    return "Tidak terdapat kategori yang dominan"


def kalimat_teratas(dim, data, total, sebutan):
    urut = sorted((d for d in data if d[1]), key=lambda d: -d[1])
    if not urut:
        return "Data tidak tersedia untuk pilihan ini."
    atas, k = puncak(urut)
    if len(atas) > 3:
        return f"Sebanyak {len(atas)} kategori memiliki jumlah {sebutan} terbanyak yang sama, yaitu masing-masing {k} orang ({persen(k, total)})."
    if len(atas) > 1:
        return (f"Dari {total} {sebutan}, jumlah terbanyak tercatat pada kategori {gabung_label(dim, atas)}, "
                f"masing-masing sebanyak {k} orang ({persen(k, total)}).")
    teks = f"Sebanyak {k} dari {total} {sebutan} ({persen(k, total)}) {FRASA[dim](atas[0])}"
    berikut = [a for a, n in urut if n == urut[1][1]] if len(urut) > 1 else []
    if len(berikut) == 1:
        teks += f", diikuti oleh {sebut(dim, berikut[0])} sebanyak {urut[1][1]} orang ({persen(urut[1][1], total)})"
    elif 1 < len(berikut) <= 3:
        teks += (f", diikuti oleh {gabung_label(dim, berikut)}, "
                 f"masing-masing sebanyak {urut[1][1]} orang ({persen(urut[1][1], total)})")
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
    jk = kartu_dim("donat", "jk", d, filter_, sebutan, judul_teratas("jk", data, len(d), sebutan),
                   kalimat_teratas("jk", data, len(d), sebutan), data)

    d = tanpa("universitas")
    luar = d[d["asal"] != "UGM"]
    u, n = len(d) - len(luar), len(d)
    judul = ("Data tidak tersedia" if not n else f"Seluruh {sebutan} berasal dari UGM" if u == n
             else f"Seluruh {sebutan} berasal dari luar UGM" if not u
             else f"Jumlah {sebutan} dari UGM dan luar UGM sama besar" if 2 * u == n
             else f"Mayoritas {sebutan} berasal dari {'UGM' if u > n / 2 else 'luar UGM'}")
    data_luar = jumlah(luar["universitas"])
    temuan = (f"Sebanyak {u} dari {n} {sebutan} ({persen(u, n)}) berasal dari UGM." if u
              else f"Tidak terdapat {sebutan} dari UGM pada pilihan ini.")
    if data_luar:
        atas, k = puncak(data_luar)
        temuan += (f" Di antara {n - u} {sebutan} dari luar UGM, jumlah terbanyak berasal dari {atas[0]}, yaitu {k} orang"
                   f" ({persen(k, n - u)})." if len(atas) == 1
                   else " Tidak terdapat universitas yang dominan di antara universitas luar UGM.")
    asal = kartu_dim("asal", "universitas", d, filter_, sebutan, judul, temuan, data_luar, ugm=u, lebar=lebar_kampus)

    d = tanpa("jenjang")
    data = jumlah(d["jenjang"], URUT["jenjang"])
    jenjang = kartu_dim("kolom", "jenjang", d, filter_, sebutan, judul_teratas("jenjang", data, len(d), sebutan),
                        kalimat_teratas("jenjang", data, len(d), sebutan), data, persen=True)

    d = tanpa("semester")
    data = jumlah(d["semester"], URUT["semester"])
    tahu = [x for x in data if x[0] in SEMESTER]
    judul = judul_teratas("semester", tahu, len(d), sebutan) if tahu else "Tahun angkatan tidak diketahui"
    semester = kartu_dim("batang", "semester", d, filter_, sebutan, judul,
                         (kalimat_teratas("semester", tahu, len(d), sebutan) if tahu else "Data semester tidak tersedia untuk pilihan ini.")
                         + " Tahun angkatan merupakan perkiraan berdasarkan semester karena tidak tercatat dalam data sumber.",
                         data, lebar=122, puncak=puncak(tahu)[0], catatan="Perkiraan berdasarkan data semester")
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
    judul = ("Data tidak tersedia" if not len(d) else "Tidak terdapat pendaftaran pada lima hari terakhir" if not lima
             else "Seluruh pendaftaran terjadi pada lima hari terakhir" if porsi == 1
             else "Sekitar separuh pendaftaran terjadi pada lima hari terakhir" if 0.48 <= porsi <= 0.52
             else f"Sebanyak {persen(lima, len(d))} pendaftaran terjadi pada lima hari terakhir")
    temuan = f"Sebanyak {lima} dari {len(d)} pendaftar ({persen(lima, len(d))}) mendaftar pada 16–20 Juli."
    if akhir:
        temuan += f" Sebanyak {akhir} orang ({persen(akhir, len(d))}) mendaftar pada hari terakhir, yaitu 20 Juli."
    hari = kartu_dim("garis", "hari", d, filter_, seb, judul, temuan, data,
                     tanda=["11 Juni", "20 Juni", "1 Juli", "10 Juli", AKHIR])

    d = saring(semua, filter_, sumber, kecuali="jam")
    data = jumlah(d["jam"], JAM, lengkap=True)
    atas, m = puncak(data)
    waktu = {WAKTU[JAM.index(a)] for a in atas}
    judul = ("Data tidak tersedia" if not atas else f"Pendaftaran terbanyak terjadi pada {waktu.pop()}" if len(waktu) == 1
             else "Waktu pendaftaran tersebar")

    def rentang(a):
        j = JAM.index(a) * 3
        return f"{j:02d}.00–{j + 2:02d}.59"

    temuan = "Data tidak tersedia untuk pilihan ini."
    if atas:
        temuan = (f"Sebanyak {m} dari {len(d)} pendaftar ({persen(m, len(d))}) mendaftar pada pukul {rentang(atas[0])}, "
                  "rentang waktu dengan pendaftaran terbanyak." if len(atas) == 1
                  else f"Pendaftaran terbanyak terjadi pada pukul {gabung([rentang(a) for a in atas])}, "
                       f"masing-masing sebanyak {m} orang ({persen(m, len(d))}).")
        biasa = d[d["hari"] != AKHIR]
        atas2, m2 = puncak(jumlah(biasa["jam"], JAM, lengkap=True))
        if len(atas2) == 1 and len(biasa) < len(d):
            hasil = "rentang tersebut tetap menjadi yang terbanyak" if atas2 == atas else f"rentang terbanyak adalah pukul {rentang(atas2[0])}"
            temuan += f" Tanpa memperhitungkan hari terakhir, {hasil} dengan {m2} dari {len(biasa)} orang ({persen(m2, len(biasa))})."
    jam = kartu_dim("kolom", "jam", d, filter_, seb, judul, temuan, data)

    d = saring(semua, filter_, sumber, kecuali="sumber")
    data = jumlah(sumber.loc[sumber["id"].isin(d["id"]), "sumber"])
    sumber_info = kartu_dim("batang", "sumber", d, filter_, seb,
                            judul_teratas("sumber", data, len(d), seb),
                            kalimat_teratas("sumber", data, len(d), seb) + " Setiap pendaftar dapat memilih lebih dari satu sumber informasi.",
                            data, lebar=104, gulir="sumber")

    atas, m = puncak(jumlah(df["jam"], JAM, lengkap=True))
    ramai = rentang(atas[0]) if len(atas) == 1 else "–"
    return {
        "kpi": [[str(n), seb if n == len(semua) else f"dari {len(semua)} {seb}"],
                [persen((df["asal"] == "UGM").sum(), n), "berasal dari UGM"],
                [str(int((df["hari"] == AKHIR).sum())), "mendaftar pada hari terakhir"],
                [ramai, f"waktu pendaftaran terbanyak ({persen(m, n)})" if len(atas) == 1 else "tidak terdapat waktu yang dominan"]],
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
    fakultas = kartu_dim("batang", "fakultas", d, filter_, seb, judul_teratas("fakultas", data, len(d), seb),
                         kalimat_teratas("fakultas", data, len(d), seb)
                         + (f" Penamaan bidang mengacu pada daftar fakultas UGM, termasuk untuk {luar} peserta dari luar UGM." if luar else ""),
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
                [ramai, f"perkiraan angkatan terbanyak ({persen(porsi, n)})" if porsi else "tidak terdapat angkatan yang dominan"]],
        "baris": [{"kolom": "1.2fr 1fr", "kartu": [fakultas, k["semester"]]},
                  {"kolom": "1.4fr 1fr .8fr", "kartu": [k["asal"], k["jenjang"], k["jk"]]}],
    }
