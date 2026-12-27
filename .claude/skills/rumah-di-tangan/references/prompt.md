# Prompt

Prompt ditulis dalam bahasa Inggris karena model gambar dan video paling patuh padanya. Ganti semua `[...]`. Kirim satu blok per pembuatan.

## DNA rumah

Tulis dari gambar pengguna, lalu salin utuh ke setiap `[DNA]`. Sebut jumlah dan letak, bukan kesan ("dua bukaan", bukan "indah").

```
[2]-storey [modern tropical] house, plot [8 x 13 m]. Roof: [thin dark-grey flat roof sloping up to the left, timber soffit with one rectangular skylight]. Upper floor: [left balcony with clear glass railing and 3-panel black-framed sliding door; dark stone pillar in the centre; right window behind vertical timber slats]. Ground floor: [recessed terrace]. Front: [black steel gate with two timber leaves, concrete fence pillars with one up-down wall lamp each, planter strip on the right]. Materials: [white plaster, grey stone, warm teak, black aluminium].
```

## Gambar kunci (9:16)

**G1 - rumah jadi.** Bila pengguna punya render, lewati teks ini dan edit rendernya ke 9:16 pada sudut ini.

```
Photorealistic architectural photograph, vertical 9:16. [DNA]. Three-quarter front view from across the street, eye level, 28mm lens, vertical lines straight. House fills the middle of the frame, top 30% is sky, bottom 20% is dark asphalt road with a white edge line. Dusk, soft blue sky with small warm clouds, warm 2700K light in every window, wall lamps on, garden uplights, faint reflections on the road. Mature tropical planting, lawn strip. No people, no cars, no text, no logo.
```

**G2 - sebelum sentuhan akhir.** Acuan: G1.

```
Edit this image. Keep the camera, framing, house geometry, openings, materials, gate, trees and road exactly identical. Change only: all interior and exterior lights are off, windows dark; flat late-afternoon light; the lawn strip is bare soil; a row of small potted plants stands on the kerb at the left, waiting to be planted. No people, no text.
```

**G3 - maket di tangan.** Acuan: G1.

```
Photorealistic smartphone photo, vertical 9:16. The exact house from the reference image as a highly detailed physical scale model, about 20 cm wide, on a thin dark base plate, resting on the open palm of one adult hand raised from the bottom of the frame. Same roof, openings, gate and materials as the reference: [DNA]. Tiny warm lights glow inside. Five natural fingers support the base from below, forearm in a plain dark jacket sleeve. Background: empty grass field with a distant tree line at golden hour, strongly out of focus. House occupies the middle third, clear sky above it for a title. Real skin texture, soft contact shadow on the palm. No text, no logo.
```

**G4 - sesaat sebelum menghantam.** Acuan: G1 dan G3.

```
Photorealistic, vertical 9:16, low camera 40 cm above the grass. The same scale-model house tilted 10 degrees, falling, 30 cm above an empty green field, slight vertical motion blur, its shadow on the grass directly below. Horizon and tree line at 45% of frame height, golden hour, clear pale sky. No hand, no people, no text.
```

**G5 - rumah utuh di lahan.** Acuan: G1. Gambar terpenting untuk sambungan.

```
Edit this image. Keep the house, gate, fence pillars, camera position, lens, perspective and the exact pixel position of the house identical. Change only the surroundings: remove the road, neighbours, trees and garden; replace them with an open green grass field and a distant tree line. Scatter concrete chunks, timber planks and stone slabs on the grass in front, thin dust in the air. All lights off, pale clear sky. No people, no text.
```

## Klip

Prompt gerak menjelaskan perjalanannya saja; wujud sudah ditentukan gambar. Tulis waktu per tahap, karena model cenderung menghabiskan durasi pada tahap pertama.

**K1 - genggam** (awal G3, 4 dtk)

```
Handheld smartphone shot. The hand holds the scale-model house steadily, with only tiny natural tremor and a very slow push-in. Background grass sways softly, tiny lights in the house glow. The model stays rigid and unchanged. No cuts, no camera shake.
```

**K2 - putar lalu lempar** (awal G3, 6-8 dtk)

```
One continuous shot, fixed camera. 0-2s: the wrist slowly turns the scale-model house about 25 degrees to reveal its side wall, then turns it back to the front. 2-3.5s: hold still. 3.5-4s: the hand dips slightly, then tosses the house forward and up. 4-5s: the house leaves the palm, rises, its dark flat underside visible, tilting gently. 5-6s: it arcs away from the camera, falling toward the field, shrinking with distance and motion-blurred. The open palm stays in the lower frame. The house stays one rigid intact object with realistic weight and gravity.
```

**K3 - hantam dan rakit** (awal G4, akhir G5, 8 dtk)

```
One continuous shot, locked low camera. 0-0.5s: the model house slams into the grass; bright flash, ring of dust bursts sideways. 0.5-2s: it crumples into a pile of concrete slabs, timber, glass panes and black steel beams that grow to full building scale. 2-3s: the pieces lift off the ground. 3-6.5s: they fly into place in construction order: steel frame, ground-floor walls, gate and fence, upper floor, windows, balcony glass, and last the roof slabs descending from above. Each joint glows with a thin golden line as it locks, then fades. 6.5-8s: the last roof piece seats, dust settles, the full-size house stands complete and still. Fast, heavy, precise, satisfying. No people, no fire.
```

**K4 - tukang dan lampu** (awal G2, akhir G1, 8 dtk)

```
Construction time-lapse, camera completely locked on a tripod, house unchanged. From the very first moment, five workers in plain grey uniforms and caps walk in quickly. Two on the balcony fit a glass panel; one mounts wall lamps by the gate; two plant the potted plants and roll out the lawn. Workers move in fast, slightly blurred time-lapse steps. Sky slides from late afternoon to dusk. 5-6.5s: lights turn on one after another, first windows, then balcony, wall lamps, garden uplights. 6.5s: workers walk out of frame. 7-8s: finished glowing house, nobody in view, completely still.
```

**Negatif** (bila modelnya punya kolomnya):

```
morphing house, extra floors, changing facade, duplicate building, warped straight lines, extra fingers, hand clipping through the model, floating without weight, camera movement in K3/K4, melted workers, text, watermark, logo
```

## Bila gagal

| Gejala | Ubah |
|---|---|
| Rumah lain muncul setelah rakitan | Pastikan G5 terpasang sebagai frame **akhir**; ulangi DNA di akhir prompt K3 |
| Rakitan selesai mendadak di ujung | Bagi dua: G4 ke gambar tengah "rangka setengah jadi", lalu ke G5 |
| Hantaman berupa larutan halus | Klip dimulai pada maket yang lebih dekat ke tanah; tulis "impact on the first frames" |
| Maket melayang seperti balon | Tambah "falls fast under real gravity, 5 kg weight"; percepat bagian jatuh saat merakit |
| Maket melengkung di tangan | Persempit putaran ke 10 derajat; tulis "rigid acrylic and wood model" |
| Jari bertambah atau menembus | Perbaiki G3 dulu; pilih gambar dengan jari terlihat jelas dan terpisah |
| Tukang melebur | Kurangi jadi tiga orang, jarak berjauhan, satu tugas tiap orang |
| Kamera K4 bergeser | "static tripod shot, zero camera motion"; hapus kata cinematic |

## Variasi

Ubah satu hal saja per video agar seri tetap dikenali: lahan (sawah, tanah kavling, pantai, lereng), cara lepas (lempar, letakkan, tiup, jatuhkan dari atas), bahan rakitan (balok kayu, kepingan kaca, lembar gambar kerja), atau bangunan (kafe, musala, ruko, vila).
