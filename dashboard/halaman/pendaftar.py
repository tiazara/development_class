import filter_grafik as fg
import hitung_statistik as h

semua, sumber = fg.muat("pendaftar"), fg.muat("sumber_info")
pilihan = fg.panel_filter("pendaftar", semua)
fg.jaga_privasi(len(h.saring(semua, pilihan, sumber)))
isi = h.halaman_pendaftar(semua, sumber, pilihan)
fg.tombol_tentang("pendaftar", isi, """
- **Data bersumber dari Master Data GIKnowledge Building 2025**, yang mencakup 408 pendaftar.
- **Tahun angkatan merupakan perkiraan.** Data sumber hanya mencatat semester, sehingga tahun angkatan dihitung dengan acuan semester ganjil 2025/2026. Semester 9 setara dengan angkatan 2021, semester 7 dengan 2022, semester 5 dengan 2023, dan semester 3 dengan 2024.
- **Sebanyak 79 pendaftar mengisi "N/A" pada pertanyaan semester.** Sebanyak 25 orang dengan jenjang alumni dikelompokkan sebagai "Alumni", sedangkan 54 orang lainnya dikelompokkan sebagai "Tidak diketahui".
- **Penulisan nama universitas telah diseragamkan**, dan jenjang tiga pendaftar dikoreksi berdasarkan nama program studinya.
- **Grafik yang dipilih sebagai filter tetap menampilkan kategori lain sebagai pembanding**, sedangkan grafik lainnya menyesuaikan dengan pilihan tersebut.
- **Data pendaftar dan peserta tidak dapat dicocokkan per orang**, sehingga dashboard ini tidak menunjukkan pendaftar yang diterima.
""")
fg.gambar("pendaftar", isi)
