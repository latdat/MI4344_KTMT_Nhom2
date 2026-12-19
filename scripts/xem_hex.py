"""Mở nhanh ảnh xám từ file .hex (đầu vào hoặc đầu ra của Verilog) bằng Pillow.
iverilog -g2012 -o build/lane.vvp rtl/pipe_reg.v rtl/simd_lane.v tb/tb_lane.v
vvp build/lane.vvp
Ví dụ:
    python scripts/xem_hex.py output/sar_hanoi_urban_256.hex
    python scripts/xem_hex.py input/sar_hanoi_urban_512.hex --save build/in.png
    python scripts/xem_hex.py demo/exp_8x8.hex --w 6 --h 6 --frame 1
"""
import argparse
import math
import sys
from pathlib import Path

from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parent))
import simd_sim as S


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("hex_file", help="đường dẫn tới file .hex")
    ap.add_argument("--w", type=int, help="chiều rộng ảnh (tự suy nếu ảnh vuông)")
    ap.add_argument("--h", type=int, help="chiều cao ảnh (tự suy nếu ảnh vuông)")
    ap.add_argument("--frame", type=int, default=0, help="chỉ số khung cần mở nếu file có nhiều khung")
    ap.add_argument("--save", help="lưu ra file ảnh (.png) thay vì mở xem trực tiếp")
    args = ap.parse_args()

    px = S.read_hex(args.hex_file)
    if args.w and args.h:
        w, h = args.w, args.h
    else:
        n = math.isqrt(px.size)
        if n * n != px.size:
            ap.error(f"Tổng {px.size} pixel không phải ảnh vuông; hãy truyền thêm --w và --h.")
        w = h = n

    frame_size = w * h
    start = args.frame * frame_size
    end = start + frame_size
    if end > px.size:
        ap.error(f"Khung {args.frame} vượt quá số pixel ({px.size}) của {args.hex_file}.")

    arr = px[start:end].reshape(h, w)
    img = Image.fromarray(arr)
    if args.save:
        Path(args.save).parent.mkdir(parents=True, exist_ok=True)
        img.save(args.save)
        print(f"Đã lưu {args.save} ({w}x{h})")
    else:
        img.show(title=f"{args.hex_file} ({w}x{h})")


if __name__ == "__main__":
    main()
