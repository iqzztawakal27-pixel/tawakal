---
name: rumah-di-tangan
description: Buat video vertikal viral "rumah miniatur di telapak tangan" (TikTok, Reels, Shorts) - maket rumah dipegang tangan di depan lahan kosong, dilempar ke lahan, menghantam tanah, pecahannya terbang dan merakit diri menjadi rumah ukuran asli, lalu tukang menyelesaikan detail dan lampu menyala. Berisi prompt gambar kunci, prompt gerak tiap klip, dan perakit otomatis (kilatan cahaya, hentakan, judul, logo, sinkron ketukan musik). Gunakan setiap kali pengguna meminta video rumah di tangan, miniatur atau maket rumah dilempar jadi rumah, rumah jatuh lalu merakit sendiri, house in hand, tiny house throw, self-assembling house, promosi desain rumah bergaya itu, atau memberi render/foto rumah dan ingin video "dari genggaman jadi nyata", walau tidak menyebut nama skill. Bukan untuk rantai fasad-denah-sketsa-cetak biru (transformasi-rumah-ai), tur menyusuri bangunan (walktrough-cinematic), atau gambar kerja (ded-rumah).
---

# Rumah di Tangan

Ceritanya satu kalimat: **desain yang bisa digenggam menjadi rumah yang bisa ditinggali.** Empat babak: genggam, lempar, rakit, huni. Penonton bertahan karena tiap babak membuka pertanyaan yang baru dijawab babak berikutnya.

Jawab dalam bahasa pengguna. `SK` = folder skill ini, `P` = folder proyek. Skrip perlu `ffmpeg` dan Python dengan `numpy` serta `pillow`.

- `references/acuan.md`: bedah video acuan per detik, termasuk kesalahannya. Baca sebelum menyusun rencana.
- `references/prompt.md`: semua prompt siap isi. Baca sebelum membuat gambar atau klip.
- `references/rakit.md`: format `rencana.json`. Baca sebelum merakit.

## 1. Kumpulkan bahan

Tanyakan sekaligus, hanya yang belum jelas:

- Rumahnya: render/foto pengguna (terbaik), atau rancangan baru dari teks. Gaya dan ukuran lahan untuk judul, misalnya "MODERN TROPICAL 8X13".
- Nama usaha, logo PNG transparan, dan ajakan bila ini iklan.
- Musik (boleh kosong; lagu tren lebih baik ditambahkan di aplikasi) dan batas biaya.

Ambil formatnya, bukan rumah, logo, atau merek milik video acuan.

Bila pengguna **hanya minta prompt**, isi semua kolom di `prompt.md` untuk rumahnya, serahkan sebagai satu daftar bernomor beserta langkah merakitnya, lalu berhenti. Tidak perlu membuat apa pun yang berbayar.

## 2. Kunci identitas rumah

Tulis **DNA rumah** (pola di `prompt.md`) dari gambar pengguna: 8-12 ciri yang bisa dihitung atau ditunjuk. DNA yang sama disalin utuh ke setiap prompt. Rumah muncul dalam tiga skala dan pecah berkeping di tengah film; tanpa DNA, model akan mengarang fasad baru. Itulah cacat terbesar video acuan.

## 3. Gambar kunci

Urutannya penting. G1 dibuat dulu dan disetujui, sisanya **mengedit G1**, bukan membuat dari nol:

| Gambar | Isi | Dipakai |
|---|---|---|
| G1 | Rumah jadi, senja, lampu menyala, jalan di depan | akhir K4, sampul |
| G2 | G1, lampu mati, tanaman masih dalam pot, rumput belum ada | awal K4 |
| G3 | Rumah G1 sebagai maket di telapak tangan, latar lahan | awal K1 dan K2 |
| G4 | Maket jatuh, sesaat sebelum menyentuh lahan, kamera rendah | awal K3 |
| G5 | Rumah G1 utuh di lahan rumput berserak puing, **kamera sama persis dengan G1** | akhir K3 |

G5 dan G1 harus berimpit (garis atap, tepi dinding, cakrawala). Peralihan lahan ke lingkungan jadi hanyalah larutan 0,5 detik; bila berimpit terlihat seperti sulap, bila tidak terlihat seperti dua foto.

Letakkan kelimanya berdampingan dan bandingkan dengan DNA: jumlah lantai dan bukaan, bentuk atap, pagar, bahan, jumlah jari. Perbaiki di sini karena gambar jauh lebih murah daripada klip. **Minta persetujuan lembar gambar sebelum membuat klip.**

## 4. Klip

| Klip | Isi | Frame | Buat | Terpakai |
|---|---|---|---|---|
| K1 | Genggam, hampir diam | awal G3 | 4 dtk | ~3 dtk |
| K2 | Putar sedikit lalu lempar | awal G3 | 6-8 dtk | ~5,5 dtk |
| K3 | Hantam, pecah, rakit | awal G4, akhir G5 | 8 dtk | ~5,5 dtk |
| K4 | Tukang, lampu menyala | awal G2, akhir G1 | 8 dtk | ~7,5 dtk |

K3 dan K4 memerlukan model yang menerima frame awal **dan** akhir (keluarga Veo dan Kling umumnya bisa). Pakai layanan yang sudah tersambung di sesi, atau siapkan daftar unggah untuk dikerjakan pengguna di Google Flow, Kling, atau sejenisnya. Matikan suara bawaan karena kecepatan klip diubah.

Hitung harga semua klip lewat fitur estimasi, bandingkan dengan saldo, sediakan cadangan 30% untuk ulangan, lalu tunggu "ya" yang jelas. Mulai dari **K3**, yang paling sering gagal; jika K3 tidak berhasil, filmnya tidak ada, jadi jangan habiskan kredit untuk yang lain dulu.

Periksa tiap klip dengan lembar frame, bukan hanya frame awal dan akhirnya:

```
ffmpeg -v error -y -i klip/K3.mp4 -vf "fps=4,scale=240:-1,tile=8x5" -frames:v 1 cek/K3.png
```

Tolak bila: rumah lain muncul setelah rakitan, jari menembus maket, maket berhenti di udara, tukang melebur, atau kamera K3/K4 bergeser. Ubah promptnya sesuai tabel "Bila gagal" di `prompt.md`; mengulang prompt yang sama hanya membuang kredit.

## 5. Rakit

Tulis `P/rencana.json` (contoh di `rakit.md`), lalu:

```
python3 $SK/scripts/rakit.py P/rencana.json P/out/pratinjau.mp4 --pratinjau
python3 $SK/scripts/rakit.py P/rencana.json P/out/final.mp4
```

Satuan panjang klip adalah **bar musik**, bukan detik. Hantaman, rumah selesai, dan lampu menyala terasa memuaskan karena jatuh di ketukan pertama. Buka lembar frame film dan lihat di sekitar tiap sambungan.

## 6. Serahkan

Kirim MP4, sampul (G3 biasanya paling mengundang klik), dan teks unggahan: judul, keterangan, 3-5 tagar. Sebutkan bahwa Anda tidak bisa mendengar musiknya, dan laporkan kredit terpakai. Mengunggah hanya bila diminta.

## Jujur kepada penonton

Babak akhir menampilkan tukang di rumah yang tampak sungguhan, jadi calon klien bisa mengira itu proyek yang sudah dibangun. Nyalakan label AI di platform dan isi `label` dengan "Visualisasi AI". Jangan menulis "proyek kami", harga, atau lama pengerjaan kecuali pengguna menyatakannya benar.
