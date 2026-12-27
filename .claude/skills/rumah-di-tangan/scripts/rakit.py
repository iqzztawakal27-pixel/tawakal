#!/usr/bin/env python3
"""Rakit klip "rumah di tangan": transisi, judul, logo, sinkron bar musik.

  rakit.py rencana.json hasil.mp4 [--pratinjau]
Format rencana: references/rakit.md
"""
import json, os, subprocess, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

def gagal(m): sys.exit("GAGAL: " + m)

def panjang(p):
    r = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", p], capture_output=True, text=True)
    if r.returncode or not r.stdout.strip(): gagal(f"tidak bisa membaca {p}")
    return float(r.stdout)

def buka(k, W, H, fps):
    """Aliran frame satu potongan, sudah dipotong, diubah kecepatannya, dan mengisi layar."""
    f = k["dur"] / (k["akhir"] - k["mulai"])
    vf = (f"setpts={f:.6f}*(PTS-STARTPTS),fps={fps},scale={W}:{H}:force_original_aspect_ratio=increase,"
          f"crop={W}:{H},setsar=1,tpad=stop_mode=clone:stop_duration=2")
    return subprocess.Popen(["ffmpeg", "-v", "error", "-ss", str(k["mulai"]), "-t", str(k["akhir"] - k["mulai"]), "-i", k["jalur"],
                             "-an", "-vf", vf, "-frames:v", str(k["n"]), "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE)

def baca(k, W, H):
    b = k["proc"].stdout.read(W * H * 3)
    if len(b) == W * H * 3: k["akhir_frame"] = np.frombuffer(b, np.uint8).reshape(H, W, 3).astype(np.float32)
    elif "akhir_frame" not in k: gagal(f"{k['klip']} tidak menghasilkan frame")
    return k["akhir_frame"]

def cahaya(W, H):
    """Peta kebocoran cahaya 0..1 (masuk dari bawah kanan) untuk satu ukuran layar."""
    y, x = np.mgrid[0:H, 0:W].astype(np.float32); x /= W; y /= H
    return np.clip(np.exp(-(((x - .75) / .8) ** 2 + ((y - 1.0) / .8) ** 2)) + .35 * np.exp(-((x + y - 1) / .25) ** 2), 0, 1)[..., None]

def kabur_v(f, r):
    if r < 2: return f
    c = np.cumsum(np.pad(f, ((r, r + 1), (0, 0), (0, 0)), mode="edge"), axis=0, dtype=np.float64)
    return ((c[2 * r:-1] - np.concatenate([np.zeros_like(c[:1]), c[:-2 * r - 2]])) / (2 * r)).astype(np.float32)[:f.shape[0]]

def huruf(font, px):
    for p in [font, "/usr/share/fonts/opentype/inter/InterDisplay-Black.otf", "/usr/share/fonts/opentype/inter/Inter-ExtraBold.otf",
              "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"]:
        if p and os.path.exists(p): return ImageFont.truetype(p, px)
    return ImageFont.load_default(px)

def teks(t, W, H, y, font, lebar=.8, besar=.06, x="tengah"):
    px = int(W * besar); F = huruf(font, px)
    while F.getlength(t) > W * lebar and px > 8: px -= 1; F = huruf(font, px)
    im = Image.new("RGBA", (W, H)); b = Image.new("RGBA", (W, H)); w = F.getlength(t)
    x0 = (W - w) / 2 if x == "tengah" else W * .04
    ImageDraw.Draw(b).text((x0, y * H), t, font=F, fill=(0, 0, 0, 170), anchor="lm")
    im = Image.alpha_composite(b.filter(ImageFilter.GaussianBlur(px * .15)), im)
    ImageDraw.Draw(im).text((x0, y * H), t, font=F, fill=(255, 255, 255, 255), anchor="lm")
    return np.asarray(im, np.float32), x0, w, px

def tempel(f, a, m=1.0):
    al = a[..., 3:] / 255 * m
    return f * (1 - al) + a[..., :3] * al

def main():
    arg = [a for a in sys.argv[1:] if not a.startswith("--")]
    if len(arg) != 2: sys.exit(__doc__)
    R = json.load(open(arg[0], encoding="utf-8")); akar = os.path.dirname(os.path.abspath(arg[0]))
    J = lambda p: os.path.join(akar, p)
    W, H = R.get("ukuran", [1080, 1920]); fps = R.get("fps", 30)
    if "--pratinjau" in sys.argv: W, H = W // 4 * 2, H // 4 * 2
    bar = 240 / R.get("bpm", 124.5); awal = R.get("bar_awal", 0); font = J(R["font"]) if R.get("font") else None
    if font and not os.path.exists(font): gagal(f"font tidak ada: {font}")

    # garis waktu: potongan k tampil di frame [a, b); larut membuat awalnya mundur menindih potongan sebelumnya
    K = R["potongan"]; t = 0.0
    for i, k in enumerate(K):
        k["jalur"] = J(k["klip"])
        if not os.path.exists(k["jalur"]): gagal(f"klip tidak ada: {k['jalur']}")
        L = panjang(k["jalur"]); k["mulai"] = k.get("mulai", 0); k["akhir"] = min(k.get("akhir", L), L)
        if k["akhir"] <= k["mulai"]: gagal(f"{k['klip']}: akhir harus sesudah mulai (klip {L:.2f} dtk)")
        k["tr"] = k.get("transisi", "potong") if i else "potong"
        if k["tr"] not in ("potong", "cahaya", "hentak", "larut"): gagal(f"transisi tidak dikenal: {k['tr']}")
        lap = k.get("larut", .5) if k["tr"] == "larut" else 0
        ujung = (awal + k["sampai_bar"] * bar if "sampai_bar" in k else t + k.get("dur", k["akhir"] - k["mulai"])) + k.get("geser", 0)
        if ujung <= t + .1: gagal(f"{k['klip']}: berakhir di {ujung:.2f}, sebelum potongan sebelumnya selesai ({t:.2f})")
        if lap and lap >= t - (K[i - 1]["a"] / fps): gagal(f"{k['klip']}: larut lebih panjang dari potongan sebelumnya")
        k["a"] = round((t - lap) * fps); k["b"] = round(ujung * fps); k["pot"] = round(t * fps)
        k["n"] = k["b"] - k["a"]; k["dur"] = k["n"] / fps; v = (k["akhir"] - k["mulai"]) / k["dur"]
        print(f"{k['a']/fps:6.2f} - {k['b']/fps:6.2f}  {k['klip']}  {k['tr']}  {v:.2f}x" + ("  PERINGATAN kecepatan" if not .7 <= v <= 2 else ""))
        t = ujung
    N = K[-1]["b"]; T = N / fps

    leak = cahaya(W, H); warna = np.array([255, 140, 45], np.float32)
    jd = R.get("judul"); aj = R.get("ajakan"); lg = R.get("logo")
    if jd: jd["g"] = teks(jd["teks"], W, H, jd.get("y", .2), font, .8, jd.get("besar", .06))
    if aj: aj["g"] = teks(aj["teks"], W, H, aj.get("y", .8), font, .8, aj.get("besar", .042))
    statis = Image.new("RGBA", (W, H))
    if lg:
        if not os.path.exists(J(lg["berkas"])): gagal(f"logo tidak ada: {J(lg['berkas'])}")
        g = Image.open(J(lg["berkas"])).convert("RGBA"); lw = int(W * lg.get("lebar", .2)); g = g.resize((lw, max(1, g.height * lw // g.width)), Image.LANCZOS)
        statis.alpha_composite(g, ((W - lw) // 2, max(0, int(H * lg.get("y", .1) - g.height / 2))))
    statis = np.asarray(statis, np.float32)
    if R.get("label"):
        a = teks(R["label"], W, H, .035, font, .4, .026, "kiri")[0]; statis = np.where(a[..., 3:] > statis[..., 3:], a * [1, 1, 1, .8], statis).astype(np.float32)
    xs = np.arange(W, dtype=np.float32)[None, :, None]; ys = np.arange(H, dtype=np.float32)[:, None, None]

    os.makedirs(os.path.dirname(os.path.abspath(arg[1])), exist_ok=True)
    cmd = ["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(fps), "-i", "-"]; lapis = []
    if R.get("musik"):
        cmd += ["-ss", str(R.get("musik_mulai", 0)), "-i", J(R["musik"])]; lapis.append((0, R.get("musik_vol", .8)))
    for s in R.get("sfx", []): cmd += ["-i", J(s["berkas"])]; lapis.append((s["detik"], s.get("vol", .8)))
    if lapis:
        fc = "".join(f"[{i}:a]aformat=sample_rates=48000:channel_layouts=stereo,volume={v},adelay={int(d*1000)}:all=1[a{i}];" for i, (d, v) in enumerate(lapis, 1))
        fc += "".join(f"[a{i}]" for i in range(1, len(lapis) + 1)) + f"amix=inputs={len(lapis)}:duration=longest:normalize=0,apad,atrim=0:{T},afade=t=out:st={max(0, T-.4)}:d=0.4,loudnorm=I=-14:TP=-1.5[au]"
        cmd += ["-filter_complex", fc, "-map", "0:v", "-map", "[au]", "-ar", "48000", "-c:a", "aac", "-b:a", "192k"]
    cmd += ["-vf", "scale=out_color_matrix=bt709:out_range=tv", "-c:v", "libx264", "-crf", "17", "-preset", "medium", "-pix_fmt", "yuv420p",
            "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-t", str(T), "-movflags", "+faststart", arg[1]]
    out = subprocess.Popen(cmd, stdin=subprocess.PIPE)

    for n in range(N):
        s = n / fps; f = None
        for k in K:
            if not k["a"] <= n < k["b"]: continue
            if "proc" not in k: k["proc"] = buka(k, W, H, fps)
            g = baca(k, W, H)
            if f is None: f = g
            else: u = (n - k["a"] + 1) / (k["pot"] - k["a"] + 1); u = u * u * (3 - 2 * u); f = f * (1 - u) + g * u
        for k in K:
            d = n - k["pot"]                       # jarak frame dari titik potong
            if k["tr"] == "cahaya" and abs(d + .5) < fps * .2:
                e = 1 - abs(d + .5) / (fps * .2); q = leak * e * 1.5 + max(0, e - .5) * 1.4; m = 1 - np.exp(-2.2 * q)
                f = f * (1 - m) + (warna + (np.array([255, 248, 225]) - warna) * np.clip(q - .15, 0, 1)) * m
            elif k["tr"] == "hentak" and abs(d + .5) < fps * .12:
                f = kabur_v(f, int(H * .05 * (1 - abs(d + .5) / (fps * .12))))
        for q in R.get("kilat", []):
            if 0 <= s - q + 1e-6 < .3: f = f + (255 - f) * (.75 * (1 - (s - q) / .3) ** 2)
        if jd and jd.get("mulai", 0) <= s < jd.get("sampai", 3):
            a, x0, w, px = jd["g"]; u = min(1, (s - jd.get("mulai", 0) + 1 / fps) / 1.3); tepi = x0 + (w + px) * u
            f = tempel(f, a, np.clip((tepi - xs) / (px * .4), 0, 1))
            if u < 1: f = f + (np.array([225, 235, 255]) - f) * .9 * np.exp(-((xs - tepi) / (px * .7)) ** 2 - ((ys - jd.get("y", .2) * H) / (px * .5)) ** 2)
        if aj and s >= aj["mulai"]: f = tempel(f, aj["g"][0], min(1, (s - aj["mulai"]) / .3))
        f = tempel(f, statis)
        try: out.stdin.write(np.clip(f, 0, 255).astype(np.uint8).tobytes())
        except BrokenPipeError: gagal("ffmpeg berhenti; periksa pesan di atas")
    out.stdin.close()
    if out.wait(): gagal("ffmpeg tidak berhasil menulis film")
    print(f"OK {arg[1]}  {T:.2f} dtk  {W}x{H}")
main()
