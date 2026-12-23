"""Ảnh chuẩn (SciPy), sinh ảnh thử và chạy mô phỏng Icarus Verilog cho bộ lọc 3x3 SIMD (trung bình hoặc Gaussian)."""
import argparse
import math
import os
import re
import subprocess
import sys
from pathlib import Path

import numpy as np
from scipy.signal import convolve2d

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")  # chữ tiếng Việt khi chuyển hướng đầu ra trên Windows

ROOT = Path(__file__).resolve().parent.parent
BUILD = ROOT / "build"
RTL = ["pipe_reg.v", "line_buffer.v", "controller.v", "window_3x3.v",
       "simd_lane.v", "gauss_lane.v", "simd_array.v", "top.v"]

# Nhân Gaussian 3x3 [1 2 1; 2 4 2; 1 2 1] / 16 (tổng trọng số 16: chia 16 là dịch phải 4 bit trong mạch)
K_GAUSS = np.array([[1, 2, 1], [2, 4, 2], [1, 2, 1]], dtype=np.int32)


def make_image(kind, w, h, seed=2026):
    """Ảnh xám 8 bit h x w. Các loại: gradient, checker, noise, zero, full, speckle, hoặc ảnh Sentinel-1 nếu có file data/<tên>_<cạnh>.npy."""
    sar_file = ROOT / "data" / f"{kind}_{w}.npy"
    if sar_file.exists():
        arr = np.load(sar_file)
        if arr.shape == (h, w):
            return arr.astype(np.uint8)
    rng = np.random.default_rng(seed)
    if kind == "gradient":
        y, x = np.mgrid[0:h, 0:w]
        return ((x * 255 // max(w - 1, 1) + y * 255 // max(h - 1, 1)) // 2).astype(np.uint8)
    if kind == "checker":
        y, x = np.mgrid[0:h, 0:w]
        return (((x // 4 + y // 4) % 2) * 255).astype(np.uint8)
    if kind == "noise":
        return rng.integers(0, 256, size=(h, w), dtype=np.uint8)
    if kind == "zero":
        return np.zeros((h, w), dtype=np.uint8)
    if kind == "full":
        return np.full((h, w), 255, dtype=np.uint8)
    if kind == "speckle":
        # Nền có cấu trúc nhân với nhiễu ngẫu nhiên Rayleigh, tạo bằng chương trình (không phải ảnh thật)
        y, x = np.mgrid[0:h, 0:w]
        base = 90 + 60 * np.sin(x / 11.0) * np.cos(y / 17.0) + 40 * ((x > w // 2) & (y > h // 3))
        speckle = rng.rayleigh(scale=1.0, size=(h, w)) / np.sqrt(np.pi / 2)
        return np.clip(base * speckle, 0, 255).astype(np.uint8)
    raise ValueError(kind)


def golden(img, op=0):
    """Ảnh chuẩn để kiểm mạch, lấy từ thư viện SciPy (không tự viết phép lọc):
    scipy.signal.convolve2d với nhân 3x3, mode="valid" (chỉ giữ pixel đủ 8 lân cận, ảnh ra (h-2) x (w-2)); số nguyên
    nên tổng chính xác. op = 0: nhân toàn 1, pixel ra = phần nguyên của tổng chia 9;
    op = 1: nhân Gaussian K_GAUSS, pixel ra = phần nguyên của tổng chia 16."""
    h, w = img.shape
    if h < 3 or w < 3:  # không có pixel ra (đúng thiết kế)
        return np.zeros((max(h - 2, 0), max(w - 2, 0)), dtype=np.uint8)
    if op == 1:
        return (convolve2d(img.astype(np.int32), K_GAUSS, mode="valid") // 16).astype(np.uint8)
    s = convolve2d(img.astype(np.int32), np.ones((3, 3), dtype=np.int32), mode="valid")
    return (s // 9).astype(np.uint8)


def write_hex(path, arr):
    Path(path).write_text("\n".join(f"{v:02x}" for v in arr.ravel()) + "\n")


def read_hex(path, allow_x=False):
    """Đọc file hex. Giá trị không xác định (x/z của Verilog) gây lỗi, trừ khi allow_x: khi đó đổi thành 0
    và trả thêm số giá trị không xác định (dùng cho phép thử đối chứng)."""
    toks = Path(path).read_text().split()
    nx = sum(1 for t in toks if not all(c in "0123456789abcdefABCDEF" for c in t))
    if nx and not allow_x:
        raise ValueError(f"{path}: {nx} giá trị không xác định (x/z)")
    arr = np.array([int(t, 16) if all(c in "0123456789abcdefABCDEF" for c in t) else 0 for t in toks], dtype=np.uint8)
    return (arr, nx) if allow_x else arr


def _rel(path):
    """Đường dẫn tương đối so với ROOT (dùng dấu /); nếu ở ổ đĩa khác thì giữ nguyên."""
    try:
        return os.path.relpath(path, ROOT).replace("\\", "/")
    except ValueError:
        return str(path)


def simulate_frames(imgs, p, b=None, stall=0, seed=0x1234ABCD, tag="run", vcd=None, rtl_dir=None, ops=None):
    """Chạy RTL với P lane trên một dãy khung ảnh cùng kích thước, đưa liên tiếp không reset giữa các khung.
    b: pixel cấp mỗi chu kỳ (mặc định p); stall: xác suất % mỗi chu kỳ bị ngắt quãng.
    rtl_dir: thư mục RTL khác (dùng cho phép thử đối chứng).
    ops: chế độ lọc của từng khung (0 trung bình, 1 Gaussian): một số dùng chung hoặc một danh sách; chỉ đổi giữa các khung.
    Trả về (danh sách ảnh ra, số liệu chu kỳ, danh sách ảnh chuẩn)."""
    h, w = imgs[0].shape
    ops = [0] * len(imgs) if ops is None else ([ops] * len(imgs) if isinstance(ops, int) else list(ops))
    assert len(ops) == len(imgs) <= 32 and set(ops) <= {0, 1}
    ops_mask = sum(o << f for f, o in enumerate(ops))
    b = p if b is None else b
    BUILD.mkdir(exist_ok=True)
    f_in, f_out, f_exp = BUILD / f"{tag}_in.hex", BUILD / f"{tag}_out.hex", BUILD / f"{tag}_exp.hex"
    vvp = BUILD / f"{tag}.vvp"
    refs = [golden(im, op) for im, op in zip(imgs, ops)]
    write_hex(f_in, np.concatenate([im.ravel() for im in imgs]))
    write_hex(f_exp, np.concatenate([r.ravel() for r in refs]))
    cmd = ["iverilog", "-g2012", f"-Ptb_top.P={p}", f"-Ptb_top.W={w}", f"-Ptb_top.H={h}",
           f"-Ptb_top.F={len(imgs)}", f"-Ptb_top.B={b}", f"-Ptb_top.STALL={stall}", f"-Ptb_top.SEED={seed}",
           f"-Ptb_top.OPS={ops_mask}", "-o", str(vvp)] + [str((rtl_dir or ROOT / "rtl") / f) for f in RTL] + [str(ROOT / "tb" / "tb_top.v")]
    subprocess.run(cmd, check=True)
    # Testbench đọc tên file vào thanh ghi 1024 bit (tối đa 128 ký tự), nên truyền đường dẫn tương đối so với ROOT
    run = ["vvp", str(vvp), f"+in={_rel(f_in)}", f"+out={_rel(f_out)}", f"+exp={_rel(f_exp)}"]
    if vcd:
        run.append(f"+vcd={_rel(vcd)}")
    out = subprocess.run(run, check=True, capture_output=True, text=True, cwd=ROOT).stdout
    m = re.search(r"RESULT (.*)", out)
    stats = {k: int(v) for k, v in (t.split("=") for t in m.group(1).split())}
    # Ảnh có W < 3 hoặc H < 3 không có pixel ra (đúng thiết kế): ảnh ra rỗng
    # Chỉ phép thử đối chứng (rtl_dir khác) mới chấp nhận pixel ra không xác định; số này ghi vào stats["x_out"]
    flat, stats["x_out"] = read_hex(f_out, allow_x=True) if rtl_dir else (read_hex(f_out), 0)
    res = flat.reshape(len(imgs), max(h - 2, 0), max(w - 2, 0))
    for f in (f_in, f_out, f_exp, vvp):
        f.unlink()
    return list(res), stats, refs


def simulate(img, p, b=None, tag="run", stall=0, vcd=None, op=0):
    """Một khung ảnh. op: 0 lọc trung bình, 1 lọc Gaussian. Trả về (ảnh ra, số liệu chu kỳ)."""
    res, stats, _ = simulate_frames([img], p, b=b, stall=stall, tag=tag, vcd=vcd, ops=op)
    return res[0], stats


def compare(res, ref):
    """Số pixel sai, sai số tuyệt đối lớn nhất, sai số tuyệt đối trung bình."""
    d = np.abs(res.astype(np.int32) - ref.astype(np.int32))
    if d.size == 0:
        return 0, 0, 0.0
    return int((d != 0).sum()), int(d.max()), float(d.mean())


def _save_frames_hex(path, frames):
    out_path = Path(path)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    flat = np.concatenate([fr.ravel() for fr in frames]) if frames else np.array([], dtype=np.uint8)
    if flat.size == 0:
        out_path.write_text("")
    else:
        write_hex(out_path, flat)


def _main():
    """Sinh ảnh chuẩn SciPy (.hex) từ file đầu vào, không chạy lại Verilog."""
    ap = argparse.ArgumentParser(
        description="Sinh ảnh chuẩn SciPy (.hex) từ file đầu vào.",
        epilog="Ví dụ:\n"
               "  python scripts/simd_sim.py input/01_hn_256.hex --ref output/01_hn_254_scipy.hex\n"
               "  python scripts/simd_sim.py input/05_rect_256x128.hex --w 256 --h 128 --ref output/05_rect_254x126_scipy.hex\n"
               "  python scripts/simd_sim.py input/08_2f_hn_256.hex --f 2 --ops 0 1 --ref output/08_2f_hn_254_scipy.hex",
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    ap.add_argument("hex_file", help="đường dẫn file .hex đầu vào")
    ap.add_argument("--w", type=int, help="chiều rộng ảnh (tự suy nếu mỗi khung vuông)")
    ap.add_argument("--h", type=int, help="chiều cao ảnh (tự suy nếu mỗi khung vuông)")
    ap.add_argument("--f", type=int, default=1, help="số khung liên tiếp trong file (mặc định 1)")
    ap.add_argument("--ops", type=int, nargs="+", default=[0], choices=[0, 1],
                    help="phép lọc cho từng khung: 0 trung bình, 1 Gaussian (truyền 1 số để dùng chung)")
    ap.add_argument("--ref", help="đường dẫn lưu file .hex ảnh chuẩn SciPy (mặc định output/<tên>_scipy.hex)")
    args = ap.parse_args()

    px = read_hex(args.hex_file)
    if args.f < 1:
        ap.error("--f phải >= 1")
    if args.w and args.h:
        w, h = args.w, args.h
    else:
        if px.size % args.f != 0:
            ap.error(f"Tổng {px.size} pixel không chia hết cho {args.f} khung; hãy truyền --w và --h.")
        per_frame = px.size // args.f
        n = math.isqrt(per_frame)
        if n * n != per_frame:
            ap.error(f"Mỗi khung có {per_frame} pixel không phải ảnh vuông; hãy truyền --w và --h.")
        w = h = n

    if px.size != w * h * args.f:
        ap.error(f"File có {px.size} pixel, không khớp {args.f} khung {w}x{h} ({w * h * args.f} pixel).")

    ops = args.ops * args.f if len(args.ops) == 1 else args.ops
    if len(ops) != args.f:
        ap.error(f"Số lượng giá trị --ops ({len(ops)}) phải bằng 1 hoặc bằng số khung F={args.f}.")

    imgs = list(px.reshape(args.f, h, w))
    ow, oh = max(w - 2, 0), max(h - 2, 0)
    refs = [golden(im, op) for im, op in zip(imgs, ops)]
    ref_path = args.ref or str(ROOT / "output" / f"{Path(args.hex_file).stem}_scipy.hex")
    _save_frames_hex(ref_path, refs)
    print(f"SciPy: {args.hex_file} ({w}x{h}, F={args.f}, OPS={ops}) -> {ow}x{oh} | Đã ghi: {ref_path}")


if __name__ == "__main__":
    _main()
