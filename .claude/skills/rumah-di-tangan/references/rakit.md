# Merakit

`rencana.json` di folder proyek; semua jalur relatif terhadapnya.

```json
{
  "ukuran": [1080, 1920], "fps": 30,
  "bpm": 124.5, "bar_awal": 1.31,
  "musik": "musik.mp3", "musik_mulai": 0, "musik_vol": 0.8,
  "potongan": [
    {"klip": "klip/K1.mp4", "mulai": 0.3, "akhir": 3.6, "sampai_bar": 1},
    {"klip": "klip/K2.mp4", "mulai": 0.0, "akhir": 6.0, "sampai_bar": 4, "geser": -0.33, "transisi": "cahaya"},
    {"klip": "klip/K3.mp4", "mulai": 0.0, "akhir": 8.0, "sampai_bar": 7, "transisi": "hentak"},
    {"klip": "klip/K4.mp4", "mulai": 0.0, "akhir": 8.0, "sampai_bar": 11, "transisi": "larut", "larut": 0.5}
  ],
  "kilat": [9.0],
  "judul": {"teks": "MODERN TROPICAL 8X13", "mulai": 0.0, "sampai": 3.2, "y": 0.2},
  "ajakan": {"teks": "KONSULTASI DESAIN: @namausaha", "mulai": 20.6, "y": 0.8},
  "logo": {"berkas": "logo.png", "lebar": 0.2, "y": 0.1},
  "label": "Visualisasi AI",
  "sfx": [{"berkas": "sfx/hantam.wav", "detik": 9.0, "vol": 0.9}]
}
```

| Kunci | Arti |
|---|---|
| `mulai`, `akhir` | bagian klip yang dipakai (detik klip); dipercepat atau diperlambat agar pas |
| `sampai_bar` | potongan berakhir di ketukan pertama bar ke-n: `bar_awal + n x 240/bpm`. Atau `dur` dalam detik |
| `geser` | geser akhir itu sekian detik. K2 berakhir 0,33 dtk **sebelum** bar supaya hantamannya, bukan potongannya, yang jatuh di ketukan |
| `transisi` | cara masuk dari potongan sebelumnya: `potong`, `cahaya` (kebocoran jingga), `hentak` (kabur vertikal), `larut` |
| `kilat` | detik kilat putih; samakan dengan hantaman |
| `y` | titik tengah, bagian dari tinggi layar. Hindari di bawah 0,82 karena tertutup keterangan TikTok |
| `font` | di tingkat atas: berkas .ttf/.otf tebal dan lebar, misalnya Montserrat Black atau Syncopate |

`bar_awal` = detik ketukan pertama yang kuat pada musik setelah `musik_mulai`. Musik lain perlu `bpm` dan `bar_awal` sendiri; jumlah bar bisa tetap. Tanpa musik, biarkan nilainya: ritmenya tetap enak, dan lagu tren ~124 BPM bisa ditempel di aplikasi.

Bunyi yang layak: desir lemparan (bar 3), hantaman berat dengan bas (bar 4), klik dan dentang rakitan, hentak atap (bar 6), klik lampu. Bila tidak ada berkasnya, buat lewat layanan bunyi yang tersambung atau biarkan musik saja.

Kecepatan lebih dari 2x atau kurang dari 0,7x diberi peringatan: di atas itu gerak tersendat, di bawahnya tampak lambat palsu. Lebih baik ubah bagian yang dipakai.
