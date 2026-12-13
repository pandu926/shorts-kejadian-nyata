# Renderer portabel 2.0

## Persiapan

Gunakan Python 3.11 atau 3.12, FFmpeg beserta FFprobe di PATH dengan encoder libx264 dan AAC, dan paket pada requirements.txt. Perintah berikut dari folder skill. Simpan hasil di ruang proyek yang bisa ditulis. Di Windows ganti lokasi python pada venv dengan Scripts/python.exe dan jalankan setiap perintah terpisah.

```bash
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python scripts/render.py demo/project.json hasil/demo.jpg --preview
.venv/bin/python scripts/render.py demo/project.json hasil/demo.mp4
```

Buka references/adegan.jpg sebelum memilih gambar. Bandingkan dengan hasil/demo.jpg saat pertama kali pindah mesin. Tinjau gambar pertama, satu klip, layar komentar dan sorotan berita. Periksa huruf aksen, outline putih, warna, transparansi, skala, lebar takarir, dan durasi. Jika perintah gagal, baca pesan kesalahan dan perbaiki penyebabnya. Jangan mengganti renderer dengan slideshow tanpa memberi tahu pengguna. Tempat keluaran dipilih baru setiap kali.

**Demo mandiri.** Folder demo mengandung bahan Roti’O yang dipotong, bukan video final yang diputar ulang. File project.json mengatur 19 adegan. Audio berupa master campuran final. Pengujian ini tidak membutuhkan jaringan setelah instalasi, cookie, kredensial TTS, atau profil suara. Demo untuk kalibrasi. Jangan bawa tokoh, komentar, logo atau rekaman Roti’O ke topik lain. Lihat demo/sumber.md untuk asal materi.

## Proyek baru

Pisahkan folder skill dari folder produksi. Contoh berikut memakai folder proyek bernama kasus. Siapkan aset di dalamnya. Buat recipe.json dengan mengadaptasi recipe.example.json yang merupakan potongan empat adegan dari produksi asli. Berkas contoh itu menjelaskan input mentah dan memerlukan aset pengguna. Untuk tes yang bisa langsung dijalankan pilih demo/project.json.

```bash
.venv/bin/python scripts/prepare.py kasus/recipe.json kasus/build
.venv/bin/python scripts/render.py kasus/build/project.json kasus/final.mp4
.venv/bin/python scripts/audit.py kasus/final.mp4 kasus/qc --joins $(cat kasus/build/joins.txt)
```

Buka kasus/build/preview.jpg setelah prepare dan sebelum render. Periksa tiap crop, teks dan identitas pembicara. Di PowerShell masukkan daftar waktu joins.txt sebagai angka dipisah spasi. Untuk satu adegan saja hilangkan --joins. Jalankan audit pada file sumber juga sebelum menetapkan in. Audit mengukur perbedaan visual. Agent tetap harus membuka gambar dan mendengarkan audio.

### Kontrak input

- Semua nama file relatif ke folder recipe.json. Gunakan berkas lokal, jangan memasukkan token, URL unduhan bertanda tangan, path di luar folder, atau profil suara.
- brand adalah nama kecil di atas layar. background adalah foto lokasi untuk pembuka dan latar buram. music berisi playful untuk musik bawaan, nama file musik lokal untuk pengganti, atau null untuk hening. Untuk musibah dan peristiwa sensitif pilih musik sesuai konteks.
- comments memakai ID internal berbentuk string. Tiap entri punya text, url publik ke sumber asli, likes jika diketahui dan color opsional berupa warna avatar. Jangan sertakan identitas akun. URL disimpan di recipe saja. Verifikasi sendiri bahwa tautan mendukung kutipan.
- shots adalah urutan adegan. Semua butuh type dan source berupa kredit pendek. Siapkan satu voice berupa WAV atau audio lain yang didukung FFmpeg untuk tiap adegan bernarasi. Reproduksi suara baru perlu rekaman atau TTS yang diizinkan. prepare membaca durasi sebenarnya, menambah pause default 0,09 detik dan membulatkan ke atas pada 30 fps. Gunakan pause 0 untuk menyambung kalimat.
- captions adalah daftar pasangan [detik relatif, teks] sesuai hasil dengar. Teks berlaku hingga cue berikutnya. Masukkan string kosong untuk menghentikannya. Pecah frasa panjang mengikuti napas sebelum font terlalu kecil. flash bernilai true menambahkan kilatan hangat 0,21 detik saat masuk.
- sfx opsional berisi [detik relatif, nama, gain puncak]. Pilih impact, whoosh, ding, pop, hit, swish, tick, riser, flash atau blip. Mulai dari gain 0,08–0,13. Jangan menaruh cue di akhir adegan jika ekornya akan terpotong. Musik turun otomatis pada location. Keluarannya dinormalisasi saat render. Tetap dengarkan kembali volume dan sinkronisasi.
- Jangan menyalin frames, offset, speech atau audio dari project.json ke proyek baru. Nilai ini milik timeline hasil prepare. Edit recipe lalu buat direktori build baru. Bila sudah mempunyai master campuran dan klip CFR siap edit, boleh langsung susun project.json dengan jumlah frame dan durasi yang konsisten.

### Sembilan tipe adegan dan penutup

1. **hook** memerlukan person berupa PNG transparan, card berupa foto bukti vertikal, title tiga baris pendek untuk konteks, detail dan konflik. Target 2–4 detik. Baris muncul tiap 65 ms. Subjek membesar, foto bukti miring 9 derajat. Untuk membuat PNG, pilih foto yang boleh digunakan, ukur titik tepi searah jarum jam dalam piksel asli dan tulis sebagai JSON seperti [[20,90],[52,10],[80,90]]. Jalankan python scripts/cutout.py foto.jpg titik.json person.png. Periksa tepi rambut, tangan dan benda. Poligon contoh hanya menjelaskan bentuk data.
2. **clip** memakai file video, in detik awal, region opsional [x,y,lebar,tinggi] di sumber, dan voice. Pilih footage yang cukup hingga akhir pause. Crop tengah otomatis ke 9:16 sesudah region. Audio sumber dibisukan. tag opsional, tag_at fraksi durasi 0–1, emphasis true untuk penekanan kuning.
3. **location** memakai file video, in, duration dalam detik, dan region bila diperlukan. Gambar dan suara dari rentang yang sama, tanpa voice. Gunakan rekaman lokasi yang bersih dan ubah region untuk mempertahankan subjek pada bidang 720 × 904. Perhatikan kode waktu asli saat menyalin dialog.
4. **photo** memakai file gambar dan labels opsional dua baris lokasi. Otomatis melakukan zoom dan crop vertikal.
5. **scroll** memakai ids berupa daftar ID komentar dari atas ke bawah. distance adalah jarak gulir dalam piksel selama adegan. Isi cukup banyak agar tidak tampak kosong.
6. **focus** memakai ids berisi tiga ID. Yang di tengah membesar dan mendapat bingkai kuning. Pilih teks yang sesuai dengan klausa yang sedang terdengar. Jika hanya satu komentar yang bisa diverifikasi, gunakan tangkapan layar anonim pada statement dan sesuaikan komposisi. Jangan mengarang dua kartu tambahan.
7. **statement** memakai file klarifikasi sekitar rasio 650:731, rect [kiri,atas,kanan,bawah] dalam koordinat kanvas final 720 × 1280. Dokumen menempati x=25–675 dan y=244–975. Pad gambar dahulu bila rasionya berbeda.
8. **article** memakai file tangkapan layar. marks berisi daftar [x,y,lebar,tinggi] dalam piksel gambar asli. Urutan menentukan sorotan kuning bertahap. Untuk pengantar gunakan daftar kosong. Pastikan tanggal dan penerbit terlihat.
9. **compare** memakai comment berupa satu ID, file artikel, crop [kiri,atas,kanan,bawah] pada gambar asli dan tag ringkas. Pilih area sekitar 3:1. Jangan menegaskan sebab akibat hanya dari urutan waktu.
10. **Penutup** menggunakan ulang tipe clip, photo atau compare dengan materi yang menjawab pembuka. Tidak ada nilai type khusus penutup.

Sesuaikan gaya dengan bukti. Satu kasus tidak wajib menggunakan semua tipe. Untuk mengubah desain, ubah parameter di scripts/render.py di salinan proyek, lalu cek kembali pratinjau. Batasi klaim kesamaan pada apa yang diuji.
