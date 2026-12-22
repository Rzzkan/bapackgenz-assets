# bapackgenz-assets

Aset animasi reusable karakter @bapackgenz (vektor 2D berlapis). Hak pakai milik pemilik akun.

- `INVENTARIS.md` : daftar aset. Cek dulu sebelum membuat baru (aturan di `CLAUDE.md`).
- `vektor/` : SVG (kepala, ekspresi, mulut)
- `vektor/pose/`, `vektor/tangan/` : badan penuh dan tangan (`src/body.py`)
- `preview/` : lembar pratinjau PNG
- `acuan/` : potongan ilustrasi acuan (Studio ID e31c1552)
- `src/` : `head.py` (gambar kepala), `faces.py` (ekspresi, mulut), `anim.py` (animasi bicara: `python3 src/anim.py suara.wav hasil.mp4`)

Bangun ulang: `python3 src/build.py` (butuh opencv-python, numpy, pillow, rsvg-convert).

Warna: kulit #F9B885, bayangan #D68E5F, bibir #F19C74, rambut #171210, kaos #322A28.
