# Bộ file `.hex` đầu vào

Mỗi file là một ảnh xám 8 bit: **mỗi dòng một pixel** (hai chữ số hex), theo thứ tự từng hàng từ trên xuống; nếu có nhiều khung thì các khung nối tiếp nhau. Testbench `tb_top.v` đọc file bằng `+in=...`. Kích thước ảnh và số khung không nằm trong file, phải truyền qua `-Ptb_top.W`, `-Ptb_top.H`, `-Ptb_top.F`.

Mọi số liệu trong slide lấy lại được chỉ từ các file này: chạy `vvp` (mạch Verilog), và dùng `python scripts/simd_sim.py <file> --ref <ảnh chuẩn>` để sinh ảnh chuẩn SciPy so sánh. Lệnh chi tiết xem `README.md` ở thư mục gốc.

## Nhóm A. Bộ demo (01 đến 14)

| File | Nội dung | Kích thước | Khung |
| :--- | :--- | :--- | :--- |
| `01_hn_256.hex` | SAR Sentinel-1 Hà Nội | 256×256 | 1 |
| `02_hn_512.hex` | SAR Sentinel-1 Hà Nội | 512×512 | 1 |
| `03_ss_256.hex` | SAR Sentinel-1 Sầm Sơn | 256×256 | 1 |
| `04_ss_512.hex` | SAR Sentinel-1 Sầm Sơn | 512×512 | 1 |
| `05_rect_256x128.hex` | ảnh chữ nhật ngang, cắt từ `01` (hàng 64, cột 0) | 256×128 | 1 |
| `06_rect_128x256.hex` | ảnh chữ nhật dọc, cắt từ `03` (hàng 0, cột 64) | 128×256 | 1 |
| `07_rect_48x20.hex` | ảnh nhỏ không vuông, cắt từ `01` (hàng 100, cột 100) | 48×20 | 1 |
| `08_2f_hn_256.hex` | 2 khung liên tiếp, cả hai là ảnh Hà Nội `01` | 256×256 | 2 |
| `09_2f_hn_ss_256.hex` | 2 khung liên tiếp: Hà Nội `01` rồi Sầm Sơn `03` | 256×256 | 2 |
| `10_3f_128x64.hex` | 3 khung liên tiếp | 128×64 | 3 |
| `11_64x64.hex` | ảnh 64×64, cắt từ `03` (hàng 96, cột 96) | 64×64 | 1 |
| `12_edge_3x3.hex`, `13_edge_4x4.hex`, `14_edge_4x2.hex` | ca biên, cắt từ `01` (hàng 120, cột 120) | 3×3, 4×4, 4×2 | 1 |

Dùng cho slide `6.1`, `6.2` (demo).

## Nhóm B. 14 ảnh của bảng kiểm "Kết quả đúng đắn" (slide `5.5`)

Chạy mỗi ảnh với `P = 1, 2, 4`, cả `OPS = 0` (trung bình) và `OPS = 1` (Gaussian): mọi lượt `sc_err = 0 extra = 0`; tổng pixel ra mỗi cấu hình lane là `802.984`.

| Nhóm | File | Nội dung | Kích thước |
| :--- | :--- | :--- | :--- |
| Giả lập (8) | `15_gradient_64.hex` | gradient | 64×64 |
| | `16_checker_64.hex` | bàn cờ | 64×64 |
| | `17_noise_64.hex` | nhiễu | 64×64 |
| | `18_zero_64.hex` | toàn 0 | 64×64 |
| | `19_full_64.hex` | toàn 255 | 64×64 |
| | `20_noise_256.hex` | nhiễu | 256×256 |
| | `21_gradient_48x20.hex` | gradient (không vuông) | 48×20 |
| | `22_noise_48x20.hex` | nhiễu (không vuông) | 48×20 |
| Nền nhân nhiễu (2) | `23_speckle_64.hex` | nền nhân nhiễu speckle | 64×64 |
| | `24_speckle_256.hex` | nền nhân nhiễu speckle | 256×256 |
| SAR thật (4) | `01_hn_256.hex`, `02_hn_512.hex`, `03_ss_256.hex`, `04_ss_512.hex` | Sentinel-1 (nhóm A) | 256 và 512 |

Số pixel ra mỗi nhóm là tổng `(W−2)(H−2)`: giả lập `85.392`, nền nhân nhiễu `68.360`, SAR `649.232`.

## Nhóm C. Điều kiện khó (slide `5.6`, `5.7`)

| File | Nội dung | Khung | Dùng cho |
| :--- | :--- | :--- | :--- |
| `17_noise_64.hex`, `23_speckle_64.hex` | hai ảnh 64×64 | 1 | ngắt quãng 30 % và 70 %, `P = 1, 2, 4` |
| `27_3f_grad_noise_speckle_64.hex` | gradient, nhiễu, nền nhân nhiễu (3 khung 64×64) | 3 | 3 khung liên tiếp, `STALL = 0` và `50`, `P = 1, 2, 4` |
| `28_2f_noise_speckle_64.hex` | nhiễu, nền nhân nhiễu (2 khung 64×64) | 2 | `B = 2` kèm ngắt quãng 50 %, `P = 4` |
| `29_3f_noise_speckle_grad_64.hex` | nhiễu, nền nhân nhiễu, gradient (3 khung 64×64) | 3 | đổi chế độ Mean, Gaussian, Mean (`OPS = 2`) |

## Nhóm D. Kích thước và hiệu năng (slide `5.12` đến `5.14`)

| File | Nội dung | Kích thước |
| :--- | :--- | :--- |
| `17_noise_64.hex`, `20_noise_256.hex` | ảnh nhiễu | 64×64, 256×256 |
| `25_noise_512.hex` | ảnh nhiễu | 512×512 |
| `26_noise_1024.hex` | ảnh nhiễu (khoảng 3 MB) | 1024×1024 |

## Nhóm E. Phép thử chèn lỗi (slide `5.8`)

| File | Nội dung | Khung |
| :--- | :--- | :--- |
| `30_noise_32.hex` | ảnh nhiễu 32×32 | 1 |
| `31_3f_noise_32.hex` | 3 khung nhiễu 32×32 | 3 |

## Nhóm F. Ca biên (slide `5.10`)

| File | Kích thước |
| :--- | :--- |
| `32_noise_3x3.hex` | 3×3 |
| `33_noise_4x3.hex` | 4×3 |
| `34_noise_4x4.hex` | 4×4 |
| `35_noise_6x5.hex` | 6×5 |
| `36_noise_2x6.hex` | 2×6 |
| `37_noise_2x2.hex` | 2×2 |
| `38_noise_4x2.hex` | 4×2 |

## Cách các file `15` đến `38` được tạo

Bằng hàm `make_image(kind, w, h, seed)` trong `scripts/simd_sim.py` (ảnh nhiễu và nền nhân nhiễu có hạt giống cố định `2026`; trong file nhiều khung, khung thứ `i` dùng hạt giống `2026 + i`), rồi ghi bằng `write_hex`. Các file này không đổi nên chạy lại cho cùng kết quả.
