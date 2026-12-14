# blender-frame-check

Periksa urutan PNG hasil render sebelum dirakit menjadi video. Alat mandiri ini berjalan di terminal dengan Python 3 dan Pillow. Satu kali jalan memeriksa satu folder, satu pola nama, dan satu resolusi. Folder sumber hanya dibaca.

**English quick start.** Check numbered PNG frames before video encoding. Install Pillow with the command below and run the bundled example. Exit 0 means clean, 1 means frame problems, and 2 means invalid arguments. Use `--format json` for automation. Blender is only needed to regenerate the demo scene.

## Coba dalam semenit

Dari folder proyek, jalankan:

```sh
python -m pip install -r requirements.txt
python frame_check.py examples/frames --start 1 --end 5 --width 64 --height 64
```

Contoh berisi empat PNG buatan berukuran 64×64. Frame ketiga sengaja dikosongkan. Hasil yang diharapkan:

```text
0003.png: hilang
5 frame diperiksa, 1 bermasalah.
```

## Periksa hasil render sendiri

```sh
python frame_check.py "folder-render" --start 1 --end 1692 --width 720 --height 1280 --prefix shot_ --digits 4
```

Contoh nama file: shot_0001.png sampai shot_1692.png. Tanpa awalan, hilangkan opsi --prefix. Program memeriksa struktur PNG, mendekode piksel, dan membandingkan dimensi. Frame yang salah adegan tetapi tetap berupa PNG valid dengan ukuran yang benar memerlukan pemeriksaan visual.

Kode keluar 0 berarti seluruh frame yang diminta lolos, 1 berarti ada masalah dalam urutan, dan 2 berarti argumen tidak valid.

## Render per langkah dan laporan JSON

Untuk render dengan Blender Frame Step 2, tambahkan `--step 2`. Jika dimulai pada frame 1, pemeriksa mencari 1, 3, 5 dan seterusnya hingga batas akhir. Untuk mengirim laporan ke alat lain, gunakan:

```sh
python frame_check.py examples/frames --start 1 --end 5 --width 64 --height 64 --format json
```

```json
{"checked": 5, "failed": 1, "issues": [{"frame": 3, "file": "0003.png", "status": "missing", "detail": "hilang"}]}
```

Program memeriksa satu urutan PNG bernomor setelah proses penulisan frame selesai. Kategori laporan: `missing` (hilang), `invalid` (isi gagal validasi), `size` (dimensi berbeda), dan `unreadable` (akses ditolak atau path berupa folder). Pemeriksaan mengharapkan chunk akhir PNG standar di akhir file. Data tambahan setelah IEND ikut ditandai. Nomor frame pada laporan bisa dipakai untuk memilih rentang render ulang.

## Uji dengan render Blender sungguhan

Uji mandiri ini memakai Blender 4.3.2, Cycles CPU, dan kubus bawaan yang diputar dari frame 1 sampai 12. Blender menghasilkan 12 PNG berukuran 320×180. Seluruh frame asli lolos pemeriksaan. Untuk menguji diagnosis, frame 0007 sengaja dilewatkan saat menyalin urutan ke folder lain. Pemeriksa menunjuk file itu secara tepat.

| Kondisi yang diuji | Keluaran aktual | Kode keluar |
|---|---|---|
| Render lengkap | `12 frame diperiksa, 0 bermasalah.` | 0 |
| Salinan tanpa frame 7 | `0007.png: hilang` lalu `12 frame diperiksa, 1 bermasalah.` | 1 |
| Setelah 0007.png disalin kembali dari render asli | `12 frame diperiksa, 0 bermasalah.` | 0 |

### Ulangi dari folder proyek

Jalankan di Bash dengan folder output baru:

```bash
blender -b --factory-startup -t 2 --python-exit-code 1 -P examples/render_scene.py -o "$PWD/frames/####" -F PNG -s 1 -e 12 -a
python frame_check.py frames --start 1 --end 12 --width 320 --height 180
```

Untuk mengulangi uji frame hilang, buat folder baru dan salin semua PNG kecuali `0007.png`. Jalankan perintah pemeriksa yang sama dengan nama folder salinan. Setelah itu, salin `0007.png` dari folder asli dan jalankan pemeriksa sekali lagi.

## Kontribusi dan laporan masalah

Jalankan tes dari folder proyek:

```sh
python -m unittest discover -s tests -v
```

Untuk melaporkan masalah, [buka issue](https://github.com/Wisnua28/blender-frame-check/issues) dengan versi Python dan Pillow, sistem operasi, pola nama frame, perintah, hasil aktual, dan hasil yang diharapkan. Contoh kecil buatan cukup untuk reproduksi. Pull request yang mengubah perilaku CLI sebaiknya menyertakan contoh atau tesnya.

Lisensi: [MIT](LICENSE).
