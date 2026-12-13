# Female V6, rekaman lokasi, dan mixing

## Pilih suara yang tepat

Siapkan profil lokal dan tentukan lokasinya melalui `$FEMALE_V6_PROFILE`. Baca field name, model, status, consent, dan voice_config_private secara lokal. Buka path konfigurasi privat yang dirujuk dan gunakan field id untuk suara. Jangan menyalin ID, token, contoh suara atau konfigurasi privat ke paket hasil. Pastikan pengguna memiliki izin untuk suara yang digunakan.

Profil Female V6 berbeda dari skill dokumenter DenkhulDoc V6, suara utama atau preset Female V5. Jika profil tidak tersedia, teruskan penyusunan bahan dan tanyakan lokasi profil atau pilihan pengganti sebelum mengklaim hasil akhir sesuai suara. Jangan mengganti suara secara diam-diam. Jika memakai layanan eksternal, ikuti otorisasi pengguna dan batas biaya yang berlaku.

Untuk lingkungan awal, mesin yang digunakan adalah Vertex AI gemini-3.8-flash-tts. Gunakan konfigurasi profil aktif yang sudah diverifikasi. Mesin tersebut tidak diperlukan untuk demo atau render dari WAV yang sudah tersedia. Siapkan WAV per adegan dengan provider yang diizinkan melalui konfigurasi lokal. Siapkan master lebih dulu bila perlu memakai efek khusus. Jangan unggah kredensial ke folder proyek.

Contoh arahan akting untuk berita ringan

> Narator perempuan Indonesia, suara bulat, luwes, jelas. Seperti bercerita ke teman, sedikit heran saat membuka, tenang ketika menyebut sumber. Sekitar 175–185 kata per menit. Beri ruang pada nominal dan nama. Hanya ucapkan naskah yang diberikan.

Untuk peristiwa sensitif, hilangkan nada mengejek dan efek reaksi yang merendahkan. Arahkan penekanan pada fakta. Jangan membuat ulang ucapan narasumber dengan suara tiruan seolah-olah rekaman asli.

## Penguncian waktu

1. Hitung anggaran kata dari detik yang benar-benar tersedia bagi narator. Contoh 55 detik dikurangi 7 detik percakapan dan 3 detik jeda menghasilkan 45 detik, sekitar 135 kata pada tempo 180.
2. Sintesis per beberapa kalimat dengan pengaturan sama. Dengarkan sambungan, nama dan singkatan. Simpan ejaan layar terpisah dari pelafalan TTS, misalnya QRIS di layar dan “kris” dalam masukan suara.
3. Potong hening awal dan akhir dengan margin konsonan. Cek napas. Gunakan durasi WAV setelah semua perubahan tempo. Simpan posisi awal tiap segmen, lalu selaraskan per frasa dengan audio sebenarnya.
4. Ekstrak gambar dan suara lokasi dari timecode yang sama. Dengarkan satu detik sebelum dan sesudah. Mundurkan awal bila kata pertama terpotong. Jangan mengisi ucapan yang tidak terdengar jelas dengan dugaan.
5. Pisahkan narasi, dialog, musik dan efek. Turunkan musik saat ada dialog. Geser klik dan swish agar tidak menutupi ucapan. Pakai bunyi penanda saat nominal atau bukti muncul. Jangan menumpuk efek pada tiap kata.
6. Dengarkan keseluruhan hasil akhir. Cek suara di ponsel dan mono. Target awal sekitar −14 LUFS terpadu dan true peak maksimal −1,5 dBTP. Ukur lagi sesudah enkode AAC.

```bash
ffmpeg -hide_banner -i final.mp4 -vn -af ebur128=peak=true:framelog=quiet -f null -
ffprobe -v error -show_entries stream=codec_name,width,height,duration,nb_frames,avg_frame_rate -of json final.mp4
```

Periksa keluaran pada pergantian suara lokasi, musik turun, kemunculan komentar dan akhir kalimat terakhir. Sinkronkan kembali bila beda durasi gambar dan audio menggeser lip-sync atau memotong kata.
