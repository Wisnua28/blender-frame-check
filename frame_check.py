"""Check a numbered PNG sequence before assembling a video."""
import argparse
import sys
from pathlib import Path

from PIL import Image


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder", type=Path)
    parser.add_argument("--start", type=int, required=True)
    parser.add_argument("--end", type=int, required=True)
    parser.add_argument("--width", type=int, required=True)
    parser.add_argument("--height", type=int, required=True)
    parser.add_argument("--prefix", default="", help="e.g. shot_ for shot_0001.png")
    parser.add_argument("--digits", type=int, default=4)
    args = parser.parse_args()
    if not args.folder.is_dir():
        parser.error("Folder tidak ditemukan.")
    if args.start > args.end or min(args.width, args.height, args.digits) < 1:
        parser.error("Periksa rentang frame, ukuran, dan jumlah digit.")

    failures = 0
    expected = (args.width, args.height)
    for number in range(args.start, args.end + 1):
        filename = f"{args.prefix}{number:0{args.digits}d}.png"
        path = args.folder / filename
        try:
            with Image.open(path) as image:
                if image.format != "PNG":
                    raise ValueError("format bukan PNG")
                image.verify()
            with Image.open(path) as image:
                image.load()
                if image.size != expected:
                    raise ValueError(f"resolusi {image.width}x{image.height}, target {args.width}x{args.height}")
        except FileNotFoundError:
            print(f"{filename}: hilang")
        except PermissionError:
            print(f"{filename}: akses ditolak")
        except (OSError, SyntaxError, ValueError, Image.DecompressionBombError) as error:
            print(f"{filename}: {error}")
        else:
            continue
        failures += 1
    print(f"{args.end - args.start + 1} frame diperiksa, {failures} bermasalah.")
    return int(bool(failures))


if __name__ == "__main__":
    sys.exit(main())
