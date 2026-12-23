# Aturan aset @bapackgenz

## WAJIB: cek aset yang ada sebelum membuat baru
1. Sebelum membuat aset apa pun (karakter, ekspresi, mulut, tangan, pose, busana, properti, latar, grafis, audio), baca `INVENTARIS.md` dan cari di folder `vektor/`.
2. Kalau sudah ada: pakai ulang. Kalau mirip: turunkan dari yang ada, jangan gambar dari nol.
3. Buat baru hanya jika memang belum ada, dan sebutkan ke Aditya apa yang dicek.
4. Setelah membuat aset baru: simpan di sini, tambahkan barisnya di `INVENTARIS.md`, lalu commit dan push.
5. Perubahan aset yang sudah disetujui dibuat sebagai versi baru (`_v2`), versi lama tidak ditimpa.

## Privasi (repo ini publik)
Tanpa wajah atau nama anak, tanpa foto asli, tanpa alamat, kontak, data pribadi, atau kunci akses.

## Aturan komik untuk reels (disetujui Aditya, 22 Des 2026)
Acuan gaya: `src/komik2.py` dan `preview/komik_sprint_jemuran_v2.png`.
1. Format: satu halaman komik, zoom in per adegan, zoom out untuk pindah adegan, gerak sederhana.
2. Layout panel tidak seragam (boleh miring atau diagonal).
3. Tiap adegan dibuat beda: latar, warna, dan sudut ambil (lebar, close-up, ekstrem). Latar tidak perlu detail, yang penting terasa pindah adegan.
4. **Layout tidak boleh monoton: tiap reels memakai susunan yang berbeda dari reels sebelumnya.** Jumlah panel mengikuti cerita (4 sampai 9).
5. Rotasi layout: A miring 9 panel (Sprint Jemuran); B satu panel besar + 4 kecil; C diagonal zig-zag 6 panel; D tiga strip lebar dengan panel sisipan; E grid patah 7 panel dengan satu panel tinggi; F panel ledakan di tengah dikelilingi panel kecil. Boleh tambah susunan baru.
6. Sebelum membuat komik baru, cek catatan layout terakhir di tabel ini, lalu tambahkan barisnya.

| Reels | Layout |
|---|---|
| Sprint Jemuran | A |
| Niat beli galon | B |
| Operasi kaos kaki sebelah | C |
| Bunyi misterius | D |

Karakter, pose, dan properti tetap mengikuti aturan cek aset di atas.

## Gaya visual feed dan komik @bapackgenz (diminta Aditya, 22 Des 2026)
Feed, carousel, dan komik reels mengikuti feed yang sudah tayang. Acuan: `acuan/feed/`.
- Latar krem `#FBF7EF`; judul tebal hitam (Poppins Black); kata kunci di blok oranye `#FF6A0D`, biru `#0B45C9`, atau lime `#C6EE27`.
- Catatan tulisan tangan (Kalam), coretan lime, bintang kuning `#FFBE1A`, `@bapackgenz` di pojok, "geser ya" di slide 1 carousel.
- Karakter bergaya stiker dengan garis putih, kaos hitam. Ukuran feed 4:5.
- Komik reels: `src/komik3.py`.
