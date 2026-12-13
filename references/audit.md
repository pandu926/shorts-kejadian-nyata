# Audit sebelum dan sesudah render

Gunakan Python 3, FFprobe, OpenCV, NumPy dan Pillow. Jalankan dari direktori skill dengan path file dan folder output absolut. Setiap audit memerlukan folder baru atau kosong. Perintah ini membaca semua frame dan membuat lembar JPEG berisi maksimal 10 gambar, urut kiri ke kanan lalu ke bawah.

```bash
python3 scripts/audit.py /proyek/arsip/klip.mp4 /proyek/qc/klip
python3 scripts/audit.py /proyek/final.mp4 /proyek/qc/final --joins 3.60 10.23 12.74
python3 scripts/audit.py /proyek/final.mp4 /proyek/qc/detail --window 10.2 10.8
```

Ulangi per sumber. Ganti angka contoh dengan batas edit nyata dari tabel adegan. Untuk analisis referensi 2 fps tambahkan --fps 2. Jika hanya meminta satu gambar per video, pilih frame representatif yang jelas setelah inspeksi.

## Cara membaca

- overview menampilkan frame pertama pada atau sesudah setiap detik, berdasarkan timestamp relatif terhadap frame pertama. Pada 2 fps intervalnya setengah detik. Kotak terakhir dibiarkan kosong jika bahan habis.
- frames.csv mencatat setiap frame mulai nol, waktu, rerata perubahan RGB, penanda kandidat dan sambungan yang diminta. FFprobe membaca timestamp aktual. Jika hasil decode tidak cocok, periksa stream video dan rotasi atau buat proxy dengan pemetaan waktu sebelum menilai.
- cuts menyertakan perubahan besar, titik sambung yang diberikan dan tiga frame di kedua sisinya jika ada. Default --threshold 14 adalah pemicu pemeriksaan, bukan jumlah cut. Gerak kamera dapat memicu banyak kandidat. Perubahan kecil atau dissolve dapat terlewat. Turunkan ambang jika perlu dan selalu sertakan titik edit yang diketahui.
- detail menampilkan seluruh frame dalam rentang --window dengan awal inklusif, akhir eksklusif. Gunakan untuk memeriksa subdetik, transisi, label dan ekspresi. Buka gambar asli jika thumbnail tidak cukup tajam.

## Analisis yang harus dilakukan

Buka lembar yang dibuat. Untuk setiap sumber, identifikasi orang, lokasi, tindakan, kecocokan waktu, tulisan, watermark, panel studio dan suara. Tandai batas aman. Bila ada presenter, bumper berita, iklan, layar gelap, transisi lama, atau cuplikan lain yang tidak sesuai, catat awal dan akhir berdasarkan detail. Presenter yang sengaja dipakai sebagai sumber harus jelas konteksnya. Jangan menyingkirkan narasumber atau kasir hanya karena mirip orang di studio.

Pada final periksa pembuka, urutan aksi, tepi crop, keterbacaan teks, tampilan komentar, wajah yang tertutup, kredensial yang bocor, transisi dan penutup. Dengarkan audio terpisah jika pemutaran audiovisual gabungan tidak tersedia. Catat apakah materi didengar atau hanya ditranskripsikan. Jangan menyatakan semua frame dilihat manual jika hanya menghitung perubahan otomatis.

## Contoh kegagalan dan perbaikan

Di Shorts Roti’O 30 fps, frame 307 sampai 320 menampilkan presenter studio. Awal 10,233 detik, akhir eksklusif 10,700 detik. Kedua sampel 10 dan 11 detik bersih. Audit per frame mendeteksi dua lonjakan, 79,21 dan 86,41. Setelah menggeser titik masuk ke adegan pembeli, perubahan pada 10,233 detik tetap wajar karena pindah dari foto gerai. Gambar di dalam interval perlu dilihat untuk memastikan isi sudah tepat.

Jika gambar saja yang salah, sesuaikan in/out sumber tanpa mengubah durasi final. Periksa apakah warna, aksi dan subtitle tetap cocok. Hindari memajukan video yang memuat percakapan tanpa memajukan suara yang sama. Untuk narasi terpisah, audio lama dapat dipertahankan bila waktunya cocok.

```bash
ffmpeg -i visual-baru.mp4 -i final-lama.mp4 -map 0:v:0 -map 1:a:0 -c copy -movflags +faststart final-v2.mp4
ffmpeg -v error -i final-lama.mp4 -map 0:a:0 -c copy -f md5 -
ffmpeg -v error -i final-v2.mp4 -map 0:a:0 -c copy -f md5 -
```

Ulangi audit pada MP4 baru. Cek durasi, jumlah frame, checksum audio jika dipertahankan dan gambar pada kedua sisi sambungan. Laporkan waktu, masalah, tindakan, bukti dan kendala tersisa.

## Pengiriman

Jika diminta GDrive Baru, pastikan remote remote pilihan pengguna tersedia. Salin hanya file yang diminta ke nama unik dengan rclone copyto --immutable. Bandingkan ukuran dan md5sum lokal dengan rclone lsjson --stat --hash. Saat terkena batas kuota, tunggu lalu cek file tujuan sebelum mengulang. Batasi percobaan ulang. Jangan membuat duplikat atau mengklaim berhasil tanpa hasil verifikasi. Bentuk tautan dari ID Drive tanpa mengubah izin berbagi.
