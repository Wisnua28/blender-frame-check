"""Periksa urutan PNG hasil render sebelum dirakit menjadi video."""
import argparse
import json
from pathlib import Path

from PIL import Image

# Chunk IEND standar: panjang nol, nama chunk, dan CRC.
PNG_END = bytes.fromhex("0000000049454e44ae426082")


def inspect_png(path, expected_size):
    """Return (status, detail) for a problem, or None for a valid frame."""
    try:
        with path.open("rb") as stream:
            with Image.open(stream) as image:
                if image.format != "PNG":
                    return "invalid", "format bukan PNG"
                image.verify()
            stream.seek(-len(PNG_END), 2)
            if stream.read() != PNG_END:
                return "invalid", "akhir PNG tidak lengkap atau ada data setelah IEND"
            stream.seek(0)
            with Image.open(stream) as image:
                if image.size != expected_size:
                    width, height = expected_size
                    return "size", f"resolusi {image.width}x{image.height}, target {width}x{height}"
                image.load()
    except FileNotFoundError:
        return "missing", "hilang"
    except PermissionError:
        return "unreadable", "akses ditolak"
    except IsADirectoryError:
        return "unreadable", "path adalah direktori"
    except (OSError, SyntaxError, ValueError, Image.DecompressionBombError) as error:
        return "invalid", str(error)
    return None


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder", type=Path)
    parser.add_argument("--start", type=int, required=True)
    parser.add_argument("--end", type=int, required=True)
    parser.add_argument("--width", type=int, required=True)
    parser.add_argument("--height", type=int, required=True)
    parser.add_argument("--prefix", default="", help="misalnya shot_ untuk shot_0001.png")
    parser.add_argument("--digits", type=int, default=4)
    parser.add_argument("--step", type=int, default=1, help="jarak antar-frame yang dirender")
    parser.add_argument("--format", choices=["text", "json"], default="text")
    args = parser.parse_args()
    if not args.folder.is_dir():
        parser.error("Folder tidak ditemukan.")
    if args.start > args.end or min(args.width, args.height, args.digits, args.step) < 1:
        parser.error("Periksa rentang frame, ukuran, jumlah digit, dan step.")
    if "/" in args.prefix or "\\" in args.prefix:
        parser.error("Prefix harus berupa awalan nama file di dalam folder.")

    numbers = range(args.start, args.end + 1, args.step)
    issues = []
    for number in numbers:
        filename = f"{args.prefix}{number:0{args.digits}d}.png"
        problem = inspect_png(args.folder / filename, (args.width, args.height))
        if problem:
            status, detail = problem
            issues.append(dict(frame=number, file=filename, status=status, detail=detail))
            if args.format == "text":
                print(f"{filename}: {detail}")

    if args.format == "json":
        print(json.dumps(dict(checked=len(numbers), failed=len(issues), issues=issues), ensure_ascii=False))
    else:
        print(f"{len(numbers)} frame diperiksa, {len(issues)} bermasalah.")
    return int(bool(issues))


if __name__ == "__main__":
    raise SystemExit(main())
