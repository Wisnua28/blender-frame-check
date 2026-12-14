# blender-frame-check

Periksa urutan PNG hasil render sebelum dirakit menjadi video. Alat mandiri ini berjalan di terminal dengan Python 3 dan Pillow. Satu kali jalan memeriksa satu folder, satu pola nama, dan satu resolusi. Folder sumber hanya dibaca.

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

## Uji dengan render Blender sungguhan

Uji mandiri ini memakai Blender 4.3.2, Cycles CPU, dan kubus bawaan yang diputar dari frame 1 sampai 12. Blender menghasilkan 12 PNG berukuran 320×180. Seluruh frame asli lolos pemeriksaan. Untuk menguji diagnosis, frame 0007 sengaja dilewatkan saat menyalin urutan ke folder lain. Pemeriksa menunjuk file itu secara tepat.

| Kondisi yang diuji | Keluaran aktual | Kode keluar |
|---|---|---|
| Render lengkap | `12 frame diperiksa, 0 bermasalah.` | 0 |
| Salinan tanpa frame 7 | `0007.png: hilang` lalu `12 frame diperiksa, 1 bermasalah.` | 1 |
| Setelah 0007.png disalin kembali dari render asli | `12 frame diperiksa, 0 bermasalah.` | 0 |

### Ulangi dari folder proyek

Dengan Blender di PATH dan dependensi Python terpasang, simpan kode berikut sebagai `scene.py`:

```python
import bpy
s = bpy.context.scene
s.render.engine = 'CYCLES'
s.cycles.device = 'CPU'
s.cycles.samples = 4
s.cycles.use_denoising = False
s.render.resolution_x = 320
s.render.resolution_y = 180
s.render.resolution_percentage = 100
cube = bpy.data.objects['Cube']
for frame, angle in [(1, 0.0), (12, 1.0)]:
    cube.rotation_euler.z = angle
    cube.keyframe_insert(data_path='rotation_euler', frame=frame)
```

Jalankan di Bash dengan folder output baru:

```bash
blender -b --factory-startup -t 2 --python-exit-code 1 -P scene.py -o "$PWD/frames/####" -F PNG -s 1 -e 12 -a
python frame_check.py frames --start 1 --end 12 --width 320 --height 180
```

Untuk mengulangi uji frame hilang, buat folder baru dan salin semua PNG kecuali `0007.png`. Jalankan perintah pemeriksa yang sama dengan nama folder salinan. Setelah itu, salin `0007.png` dari folder asli dan jalankan pemeriksa sekali lagi.
