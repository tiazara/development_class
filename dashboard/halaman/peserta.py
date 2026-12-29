import filter_grafik as fg
import hitung_statistik as h

semua = fg.muat("peserta")
pilihan = fg.panel_filter("peserta", semua)
fg.jaga_privasi(len(h.saring(semua, pilihan)))
isi = h.halaman_peserta(semua, pilihan)
fg.tombol_tentang("peserta", isi, """
- **Data bersumber dari Master Data GIKnowledge Building 2025**, yang mencakup 222 peserta.
- **Tahun angkatan merupakan perkiraan.** Data sumber hanya mencatat semester, sehingga tahun angkatan dihitung dengan acuan semester ganjil 2025/2026. Semester 9 setara dengan angkatan 2021, semester 7 dengan 2022, semester 5 dengan 2023, dan semester 3 dengan 2024.
- **Sebanyak 59 peserta tidak memiliki data angka semester**, terdiri atas 8 orang yang tercatat sebagai "Alumni" dan 51 orang yang tercatat "N/A". Dari 51 orang tersebut, 23 orang tanpa keterangan jenjang pada nama program studinya diperkirakan sebagai alumni, sedangkan 28 orang dikelompokkan sebagai "Tidak diketahui".
- **Jenjang ditentukan berdasarkan nama program studi dan semester** karena data peserta tidak memuat kolom jenjang.
- **Penamaan bidang mengacu pada daftar fakultas UGM**, termasuk untuk 13 peserta dari luar UGM.
- **Grafik yang dipilih sebagai filter tetap menampilkan kategori lain sebagai pembanding**, sedangkan grafik lainnya menyesuaikan dengan pilihan tersebut.
- **Data pendaftar dan peserta tidak dapat dicocokkan per orang**, sehingga dashboard ini tidak menunjukkan tingkat penerimaan.
""")
fg.gambar("peserta", isi)
