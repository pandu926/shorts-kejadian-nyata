# Riset, sumber, dan komentar

## Memilih topik

Bila topik bebas, bandingkan beberapa kandidat berdasarkan hal berikut.

- Apakah ada kejadian yang bisa ditunjukkan dalam tiga detik tanpa menyesatkan?
- Apakah sumber pertama memperlihatkan konteks sebelum dan sesudah momen viral? Apakah unggahan lain hanya mengulang klip yang sama?
- Apakah pihak yang disorot pernah memberi klarifikasi, menjawab, membantah, atau mengoreksi? Cari perkembangan terbaru hingga tanggal pengerjaan.
- Adakah komentar yang benar-benar berbeda penalarannya? Kritik kebijakan dan pembelaan terhadap pekerja dapat muncul bersamaan. Jangan menyebutnya dukungan terhadap kebijakan jika bukan itu maksudnya.
- Apakah ada materi yang bisa digunakan secara bertanggung jawab? Hindari mengekspos alamat, nomor pribadi, dan identitas sensitif yang tidak penting.

Jika peristiwa lama, tampilkan bulan dan tahun sejak awal. Jangan memberi kesan peristiwa baru. Pisahkan tanggal kejadian, unggahan dan pemberitaan. Jika ada sengketa, atribusikan klaim kepada pihak yang menyatakannya. Utamakan bukti primer dan konfirmasi independen bila tersedia.

## Jika pengguna meminta outlier

Catat waktu pengambilan, daftar ID unik, tanggal unggah, views, URL, dan format. Bandingkan Shorts dengan Shorts. Contoh metode untuk sampel cukup besar adalah pagar atas Q3 + 1,5 × (Q3 − Q1) dan rasio views terhadap median. Laporkan metode kuartil, jumlah data hilang, usia video dan keterbatasan. Jangan anggap angka kosong sebagai nol. Bila median nol, laporkan peringkat tanpa membagi dengan nol. Jika yang melampaui pagar kurang dari permintaan, tandai sisanya sebagai kandidat tambahan. Pelajari juga video biasa sebelum menyimpulkan ciri pembeda.

## Pengambilan video

Gunakan yt-dlp dan cookie yang tersedia untuk akses yang diizinkan. Buat salinan sementara dengan izin privat agar berkas asli tidak berubah. Jangan mencetak cookie, URL streaming bertanda tangan atau token ke laporan. Jika sumber tidak dapat diakses, gunakan sumber publik lain dan jelaskan keterbatasan. Contoh Bash dari folder proyek.

```bash
mkdir -p arsip
yt-dlp --js-runtimes node --write-info-json --write-comments \
  --extractor-args 'youtube:max_comments=100,100,0,0;comment_sort=top' \
  -f 'bv*[ext=mp4]+ba[ext=m4a]/b[ext=mp4]/best' --merge-output-format mp4 \
  -o 'arsip/%(id)s.%(ext)s' "$URL"
```

Tambahkan --cookies dengan path salinan privat bila perlu. Jika komentar gagal diambil, coba unduh medianya terpisah. Untuk YouTube, ID komentar dapat disambungkan ke URL video dengan parameter lc. Verifikasi setiap teks dengan data asal. Jangan sertakan JSON mentah dalam paket publik.

## Catatan wajib produksi

Simpan satu baris per klaim atau per potongan. Format CSV yang disarankan.

```csv
id,klaim,jenis,penerbit,url,tanggal_kejadian,tanggal_terbit,sumber_in,sumber_out,final_in,final_out,status,catatan_hak
```

Untuk komentar simpan teks asli, ID, tautan dan tanggal ambil secara privat. Pilih komentar relevan, bukan hanya yang paling kasar. Periksa konteks induk jika berupa balasan. Hilangkan akun dan avatar yang tidak perlu. Jika menata ulang, tulis “Komentar YouTube • akun disamarkan”. Tandai pemotongan dengan elipsis. Bedakan parafrasa dari kutipan. Jangan mengarang likes, tanggal, nama atau komentar. Jika hanya satu posisi ditemukan, nyatakan demikian. Jangan mengklaim sampel mewakili semua penonton.

Periksa hak pakai sebelum publikasi. Kredit menunjukkan asal. Kredit sendiri tidak memastikan izin penggunaan ulang.
