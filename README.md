# Shorts Kejadian Nyata

Skill Codex untuk menyusun berita vertikal berbahasa Indonesia dari rekaman kejadian, komentar publik dan klarifikasi. Termasuk skrip Python untuk memeriksa potongan pendek yang mudah terlewat saat meninjau video satu frame per detik.

[Unduh skill ZIP](https://github.com/pandu926/shorts-kejadian-nyata/releases/latest/download/shorts-kejadian-nyata.zip) · [Unduh video contoh](https://raw.githubusercontent.com/pandu926/shorts-kejadian-nyata/main/contoh/RotiO-Female-V6-V2.mp4) · [Sumber video](contoh/sumber.md)

<a href="https://raw.githubusercontent.com/pandu926/shorts-kejadian-nyata/main/contoh/RotiO-Female-V6-V2.mp4"><img src="contoh/RotiO-cover.jpg" width="240" alt="Contoh Shorts Roti’O di Halte Monas"></a>

**Roti’O di Halte Monas** · 58 detik · 720 × 1280 · 30 fps · Narasi sintetis Female V6 dan suara asli di lokasi. Hak penggunaan ulang materi pihak ketiga belum diverifikasi.

## Instalasi

Ekstrak ZIP rilis ke dalam folder skills Codex atau gunakan Git.

```bash
git clone https://github.com/pandu926/shorts-kejadian-nyata.git ~/.codex/skills/shorts-kejadian-nyata
```

Buka sesi Codex baru dan coba perintah berikut.

> $shorts-kejadian-nyata Buat satu Shorts dari peristiwa nyata dengan rekaman lokasi, komentar berbeda pendapat, dan klarifikasi terbaru. Periksa setiap potongan sebelum menyerahkan MP4.

[SKILL.md](SKILL.md) memandu produksi. Skrip yang disertakan menjalankan audit visual. Produksi memerlukan sumber media, alat editing, dan narator atau layanan suara yang tersedia bagi pengguna. Profil privat Female V6, kredensial, dan cookie tidak disertakan.

## Audit mandiri

Siapkan Python 3, FFmpeg dan FFprobe. Dari direktori repositori jalankan perintah berikut dengan folder keluaran yang masih kosong.

```bash
python3 -m pip install numpy pillow opencv-python-headless
python3 scripts/audit.py contoh/RotiO-Female-V6-V2.mp4 qc --window 10.2 10.8
```

Buka lembar overview, cuts dan detail. Masing-masing berisi maksimal 10 gambar. File frames.csv mencatat perubahan tiap frame. Pada versi awal, presenter terlihat selama 14 frame di antara detik ke-10 dan ke-11. Versi contoh sudah diperbaiki. [Panduan membaca hasil audit](references/audit.md) menjelaskan cara memeriksa sambungan dan membedakan gerakan kamera dari pergantian adegan.
