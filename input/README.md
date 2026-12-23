# Bộ ảnh thử

Mỗi file là một ảnh xám 8 bit, mỗi dòng ghi một pixel dạng hai chữ số hex, theo thứ tự từng hàng từ trên xuống. File có nhiều khung thì các khung nối tiếp nhau. Kích thước ảnh và số khung không ghi trong file mà truyền qua các tham số `W`, `H`, `F` khi biên dịch.

## Ảnh Sentinel-1 và ảnh cắt từ Sentinel-1

Ảnh gốc là hai sản phẩm Sentinel-1 GRD (ESA Copernicus), khu vực Hà Nội ngày 07/08/2026 và ven biển Sầm Sơn ngày 26/07/2026, đã cắt và đưa về thang 8 bit.

| File | Nội dung | Kích thước | Số khung |
| --- | --- | --- | --- |
| `01_hn_256.hex`, `02_hn_512.hex` | Hà Nội | 256×256, 512×512 | 1 |
| `03_ss_256.hex`, `04_ss_512.hex` | Sầm Sơn | 256×256, 512×512 | 1 |
| `05_rect_256x128.hex` | Ảnh chữ nhật ngang | 256×128 | 1 |
| `06_rect_128x256.hex` | Ảnh chữ nhật dọc | 128×256 | 1 |
| `07_rect_48x20.hex` | Ảnh chữ nhật nhỏ | 48×20 | 1 |
| `08_2f_hn_256.hex` | Ảnh Hà Nội lặp lại hai lần | 256×256 | 2 |
| `09_2f_hn_ss_256.hex` | Hà Nội rồi Sầm Sơn | 256×256 | 2 |
| `10_3f_128x64.hex` | Ba khung liên tiếp | 128×64 | 3 |
| `11_64x64.hex` | Ảnh nhỏ | 64×64 | 1 |
| `12_edge_3x3.hex`, `13_edge_4x4.hex`, `14_edge_4x2.hex` | Ca biên | 3×3, 4×4, 4×2 | 1 |

## Ảnh giả lập

| File | Nội dung | Kích thước | Số khung |
| --- | --- | --- | --- |
| `15_gradient_64.hex`, `21_gradient_48x20.hex` | Dốc sáng | 64×64, 48×20 | 1 |
| `16_checker_64.hex` | Bàn cờ | 64×64 | 1 |
| `17_noise_64.hex`, `20_noise_256.hex`, `25_noise_512.hex`, `26_noise_1024.hex` | Nhiễu ngẫu nhiên | 64×64 đến 1024×1024 | 1 |
| `22_noise_48x20.hex`, `30_noise_32.hex` | Nhiễu ngẫu nhiên | 48×20, 32×32 | 1 |
| `18_zero_64.hex`, `19_full_64.hex` | Toàn 0, toàn 255 | 64×64 | 1 |
| `23_speckle_64.hex`, `24_speckle_256.hex` | Nền nhân nhiễu hạt (speckle) | 64×64, 256×256 | 1 |
| `27_3f_grad_noise_speckle_64.hex` | Dốc sáng, nhiễu, nền nhân nhiễu | 64×64 | 3 |
| `28_2f_noise_speckle_64.hex` | Nhiễu, nền nhân nhiễu | 64×64 | 2 |
| `29_3f_noise_speckle_grad_64.hex` | Nhiễu, nền nhân nhiễu, dốc sáng | 64×64 | 3 |
| `31_3f_noise_32.hex` | Nhiễu ngẫu nhiên | 32×32 | 3 |
| `32_noise_3x3.hex` đến `38_noise_4x2.hex` | Ca biên, kích thước ghi trong tên file | 2×2 đến 6×5 | 1 |

## Chạy mạch với một ảnh trong thư mục này

Lấy ví dụ `05_rect_256x128.hex` với bộ lọc Gaussian. Trước hết tạo ảnh chuẩn bằng SciPy (cần Python, cài thư viện bằng `pip install -r requirements.txt`):

```bash
python scripts/simd_sim.py input/05_rect_256x128.hex --w 256 --h 128 --f 1 --ops 1 --ref build/exp.hex
```

Sau đó chạy mạch và so với ảnh chuẩn:

```bash
iverilog -g2012 "-Ptb_top.P=4" "-Ptb_top.W=256" "-Ptb_top.H=128" "-Ptb_top.F=1" "-Ptb_top.OPS=1" -c demo/filelist.f -o build/run.vvp
vvp build/run.vvp +in=input/05_rect_256x128.hex +exp=build/exp.hex +out=build/out.hex
```

Với file nhiều khung, `--ops` nhận một giá trị cho mỗi khung. Ví dụ `--f 3 --ops 0 1 0` tương ứng với `F=3` và `OPS=2`.

## Kết quả mẫu

Mọi cấu hình dưới đây cho 0 pixel sai và 0 pixel thừa.

| File vào | P | W×H | F | OPS | Số pixel ra | Độ trễ | Tổng chu kỳ |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `01_hn_256.hex` | 4 | 256×256 | 1 | 0 hoặc 1 | 64.516 | 134 | 16.390 |
| `02_hn_512.hex` | 4 | 512×512 | 1 | 0 hoặc 1 | 260.100 | 262 | 65.542 |
| `03_ss_256.hex` | 4 | 256×256 | 1 | 0 hoặc 1 | 64.516 | 134 | 16.390 |
| `04_ss_512.hex` | 4 | 512×512 | 1 | 0 hoặc 1 | 260.100 | 262 | 65.542 |
| `05_rect_256x128.hex` | 4 | 256×128 | 1 | 0 | 32.004 | 134 | 8.198 |
| `06_rect_128x256.hex` | 4 | 128×256 | 1 | 0 | 32.004 | 70 | 8.198 |
| `07_rect_48x20.hex` | 4 | 48×20 | 1 | 0 | 828 | 30 | 246 |
| `08_2f_hn_256.hex` | 4 | 256×256 | 2 | 2 | 129.032 | 134 | 32.774 |
| `09_2f_hn_ss_256.hex` | 4 | 256×256 | 2 | 0 | 129.032 | 134 | 32.774 |
| `10_3f_128x64.hex` | 4 | 128×64 | 3 | 2 | 23.436 | 70 | 6.150 |
| `11_64x64.hex` | 1 | 64×64 | 1 | 0 | 3.844 | 136 | 4.102 |
| `11_64x64.hex` | 2 | 64×64 | 1 | 0 | 3.844 | 71 | 2.054 |
| `11_64x64.hex` | 4 | 64×64 | 1 | 0 | 3.844 | 38 | 1.030 |
| `11_64x64.hex` | 8 | 64×64 | 1 | 0 | 3.844 | 22 | 518 |
| `11_64x64.hex` (B = 2, STALL = 30) | 4 | 64×64 | 1 | 0 | 3.844 | 97 | 2.864 |
| `12_edge_3x3.hex` | 1 | 3×3 | 1 | 0 | 1 | 14 | 15 |
| `13_edge_4x4.hex` | 4 | 4×4 | 1 | 0 | 4 | 8 | 10 |
| `14_edge_4x2.hex` | 4 | 4×2 | 1 | 0 | 0 | không có | không có |
