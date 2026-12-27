import filter_grafik as fg
import hitung_statistik as h

semua, sumber = fg.muat("pendaftar"), fg.muat("sumber_info")
pilihan = fg.panel_filter("pendaftar", semua)
fg.jaga_privasi(len(h.saring(semua, pilihan, sumber)))
isi = h.halaman_pendaftar(semua, sumber, pilihan)
fg.tombol_tentang("pendaftar", isi, """
- **Sumber:** Master Data GIKnowledge Building 2025, 408 pendaftar.
- **Tahun angkatan adalah perkiraan, bukan data asli.** Data hanya mencatat semester, lalu diturunkan untuk semester ganjil 2025/2026: semester 9 = 2021, 7 = 2022, 5 = 2023, 3 = 2024.
- **Sebanyak 79 pendaftar menjawab "N/A" pada pertanyaan semester.** Mereka ditulis "Alumni" jika jenjangnya alumni (25 orang), dan "Tidak diketahui" jika bukan (54 orang).
- **Penulisan nama universitas disamakan**, dan jenjang 3 orang diperbaiki berdasarkan nama program studinya.
- **Saat satu kategori dipilih**, grafiknya tetap menampilkan kategori lain sebagai pembanding, sedangkan grafik lain mengikuti pilihan itu.
- **Data pendaftar dan peserta tidak bisa dicocokkan per orang**, jadi dashboard ini tidak menunjukkan siapa yang diterima.
""")
fg.gambar("pendaftar", isi)
