import filter_grafik as fg
import hitung_statistik as h

semua = fg.muat("peserta")
pilihan = fg.panel_filter("peserta", semua)
fg.jaga_privasi(len(h.saring(semua, pilihan)))
isi = h.halaman_peserta(semua, pilihan)
fg.tombol_tentang("peserta", isi, """
- **Sumber:** Master Data GIKnowledge Building 2025, 222 peserta.
- **Tahun angkatan adalah perkiraan, bukan data asli.** Data hanya mencatat semester, lalu diturunkan untuk semester ganjil 2025/2026: semester 9 = 2021, 7 = 2022, 5 = 2023, 3 = 2024.
- **Sebanyak 59 peserta tidak punya angka semester:** 8 tertulis "Alumni" dan 51 "N/A". Dari yang "N/A", 23 orang tanpa keterangan jenjang di nama prodinya diperkirakan alumni, dan 28 orang ditulis "Tidak diketahui".
- **Jenjang ditentukan dari nama program studi dan semester**, karena data peserta tidak punya kolom jenjang.
- **Nama bidang mengikuti pilihan fakultas UGM**, termasuk untuk 13 peserta dari luar UGM.
- **Saat satu kategori dipilih**, grafiknya tetap menampilkan kategori lain sebagai pembanding, sedangkan grafik lain mengikuti pilihan itu.
- **Data pendaftar dan peserta tidak bisa dicocokkan per orang**, jadi dashboard ini tidak menunjukkan tingkat penerimaan.
""")
fg.gambar("peserta", isi)
