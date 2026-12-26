# Sehari Beres (alat jadwal konten)

Dari sesi "Social media content management tool". Status per 26 Des 2026.

## Apa ini
- Web buat upload semua konten dalam sehari (feed, reels, story, carousel), lalu diposting otomatis lewat Buffer.
- Harus gratis. Dipakai dari HP. Akun tersambung: kz.grads dan kz.weddings. TikTok belum.
- Jalan di Cloudflare (Worker dan database D1).

## Status
- Versi online udah jalan, termasuk atur posisi foto.
- Menu ganti kata sandi dan versi GitHub udah jadi dan lolos tes simulasi, tapi belum dipasang.
- Langkah berikutnya: ambil Database ID "sehari-beres" dari Cloudflare, lalu sambungin ke GitHub.

## Penting
- Kodenya **belum ada di repo ini**, masih di laptop pemilik.
- Simpan kodenya di repo **private** sendiri, jangan di sini, karena repo ini publik.
- Jangan sambungin Cloudflare ke GitHub sebelum Database ID diisi. Kalau salah, web bisa kebuka dengan database kosong.
- Token, kata sandi, dan API key jangan pernah ditulis di repo atau di chat.
