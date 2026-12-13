---
name: shorts-kejadian-nyata
description: Buat, revisi, atau audit Shorts berita Indonesia bergaya Gak Bisa Diam (@gbsdm_id) dari kejadian nyata, rekaman lokasi, komentar publik dan klarifikasi. Gunakan untuk gaya Roti’O, narasi Female V6, atau membersihkan klip presenter yang terselip. Untuk tugas audit saja, jangan membuat ulang seluruh video.
---

# Shorts kejadian nyata

Tentukan keluaran dari pesan pengguna. Jika pengguna meminta satu video, kerjakan hingga MP4 siap diperiksa. Jika hanya meminta riset atau audit, batasi hingga temuan dan bukti yang diminta. Pertahankan keputusan pengguna tentang topik, suara, durasi, sumber dan tujuan unggahan.

## Versi 2.0 • Mulai dari contoh yang bisa dijalankan

Untuk produksi atau revisi dengan gaya Roti’O, buka [panduan renderer](references/portabel.md), lihat [19 contoh adegan](references/adegan.jpg) dan baca [timeline](demo/project.json) sebelum mendesain. Gunakan scripts/prepare.py dan scripts/render.py sebagai jalur utama. Panduan prosa saja tidak menetapkan posisi, ukuran, efek, dan waktu secara konsisten. Jika pengguna menyediakan format atau alat lain, hormati pilihannya dan cocokkan pratinjau dengan contoh.

Saat pindah lingkungan, uji render pratinjau demo secara lokal. Buat proyek baru dari recipe.example.json dengan aset milik kasus baru. Jangan mengekspor video contoh sebagai jawaban permintaan produksi baru. Simpan bukti sumber, identitas footage, dan audio narator per adegan. Jika profil suara tidak tersedia, teruskan bagian independen dan laporkan keterbatasan. Jangan memakai dialog demo untuk narasi baru.

## Urutan produksi

1. **Pilih kejadian.** Bila tema bebas dalam konteks kanal ini, cari peristiwa nyata dengan konflik yang mudah dipahami, bukti audiovisual, komentar publik berbeda sudut pandang, dan perkembangan yang bisa dicek. Hindari menggantinya dengan teka-teki atau kejadian rekaan. Jangan menjanjikan viral. Ikuti [riset](references/riset.md).
2. **Periksa bahan sebelum menulis.** Unduh sumber yang dapat diakses, ekstrak satu frame per detik dari setiap video, cek potongan, dan dengarkan percakapan yang akan dipakai. Catat rentang yang bersih. Jalankan [audit](references/audit.md) pada sumber dan hasil akhir.
3. **Susun cerita.** Pilih satu pertanyaan utama yang bisa dijawab rekaman, dokumen atau respons. Pisahkan fakta dari reaksi warganet. Ikuti [naskah dan editing](references/produksi.md). Simpan naskah dan tabel adegan dalam proyek.
4. **Kunci audio.** Default proyek ini Female V6. Cocokkan profil, dengarkan pengucapan, tempatkan audio lokasi, lalu tentukan waktu potongan dan subtitle dari audio akhir. Baca [audio](references/audio.md).
5. **Edit.** Buat recipe.json, jalankan prepare, periksa preview.jpg dan render MP4 dari project.json hasil prepare. Buka dengan komposisi tokoh dan konflik, masuk ke bukti, tampilkan pro dan kontra sesuai sumber, lalu sampaikan perkembangan. Gunakan identitas visual orisinal. Jika format sumber mendatar, cek hasil crop tiap adegan.
6. **Periksa MP4 hasil ekspor.** Jalankan skrip audit, buka gambar keluarannya, tonton atau dengarkan ulang bagian yang meragukan, perbaiki dan ekspor ulang. Deteksi perubahan piksel hanya membantu memilih frame. Jangan mengklaim validasi isi otomatis.
7. **Serahkan.** Berikan MP4, catatan sumber, dan ringkasan batas verifikasi. Jika keluhan menyangkut frame, lampirkan bukti sebelum dan sesudah. Jika pengguna meminta unggah, gunakan tujuan yang disebut, verifikasi MD5 dan ukuran serta sampaikan tautan. Jangan mengubah izin berbagi tanpa instruksi.

## Untuk revisi

Mulai dari file final yang benar. Bandingkan checksum lokal dan tujuan jika tersedia. Pertahankan versi lama serta bagian yang disetujui. Jika hanya gambar yang berubah, salin audio tanpa enkode ulang. Jika suara berubah, sinkronkan ulang seluruh bagian yang terdampak. Gunakan nama versi baru dan jelaskan waktu, sebab, serta cakupan perbaikan. Bila perubahan belum terverifikasi, jelaskan bagian yang masih perlu diperiksa.
