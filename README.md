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
