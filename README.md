# Bộ tăng tốc SIMD đa lane cho lọc ảnh 3×3: trung bình và Gaussian (Verilog)

Đồ án nhóm môn MI4344 – Kiến trúc máy tính, Khoa Toán-Tin, Đại học Bách khoa Hà Nội.

Kho mã này chứa mã Verilog của bộ lọc ảnh 3×3 theo kiểu SIMD với P lane, gồm lọc trung bình và lọc Gaussian (nhân 1-2-1 / 2-4-2 / 1-2-1, chia 16) chọn lúc chạy bằng tín hiệu `op_mode`, ảnh chuẩn lấy từ thư viện SciPy (`scipy.signal.convolve2d`), testbench tự kiểm, các script chạy thí nghiệm, kết quả đo và báo cáo. Mỗi lane là một pipeline 5 stage; hệ thống nhận P pixel mỗi chu kỳ và cho ra P pixel đã lọc khi pipeline đã đầy.

## Kết quả chính

Mọi số liệu đo bằng mô phỏng Icarus Verilog ở cùng chu kỳ xung nhịp, ảnh 256×256 (chi tiết trong báo cáo `Do_an_SIMD_Verilog.pdf` và `results/tables.md`).

| Số lane | Throughput ổn định (pixel/chu kỳ) | Tổng chu kỳ | Speedup so với 1 lane |
| --- | --- | --- | --- |
| 1 | 0,992 | 65.542 | 1,000 |
| 2 | 1,984 | 32.774 | 2,000 |
| 4 | 3,969 | 16.390 | 3,999 |
| 8 | 7,938 | 8.198 | 7,995 |

- Không có pixel sai nào so với ảnh chuẩn SciPy ở mọi ảnh thử và mọi cấu hình lane đã kiểm tra.
- Tổng số chu kỳ khớp công thức ⌈W·H/P⌉ + 6, trong đó 6 là độ sâu pipeline.
- Nếu nguồn chỉ cấp B < P pixel mỗi chu kỳ thì throughput chỉ xấp xỉ B·(W−2)/W, thêm lane vượt quá B không giúp gì.
- Chưa có số đo chu kỳ xung nhịp của mạch thật; mọi so sánh hiệu năng là theo số chu kỳ mô phỏng.
- Báo cáo còn có phần thử trên ảnh radar Sentinel-1 thật. Ảnh và script chuẩn bị ảnh không nằm trong kho này; nếu không có thư mục `data/` thì `run_experiments.py` tự bỏ qua các ca ảnh thật.

## Cấu trúc thư mục

| Đường dẫn | Nội dung |
| --- | --- |
| `rtl/` | 8 module Verilog: `top`, `line_buffer`, `window_3x3`, `controller`, `simd_array`, `simd_lane` (lọc trung bình), `gauss_lane` (lọc Gaussian), `pipe_reg` |
| `tb/` | `tb_lane.v` (kiểm lane lọc trung bình), `tb_gauss.v` (kiểm lane Gaussian) và `tb_top.v` (kiểm toàn hệ thống, tự so với ảnh chuẩn) |
| `scripts/` | `simd_sim.py` (ảnh chuẩn SciPy, chuyển `.hex` và trình chạy mô phỏng), `run_experiments.py`, `thu_tham_so.py`, `demo_dau_vao.py`, `xem_hex.py`, `danh_gia_sar.py`, `prepare_sar_data.py` |
| `report_tools/` | Các script hỗ trợ dựng báo cáo, slide và vẽ hình minh họa (`build_thesis.py`, `build_slides.py`, `slide_kit.py`, `check_slides.py`, `export_pptx_pdf.ps1`, `make_*.py`). Thư mục này bị `.gitignore` loại khỏi bản clone sạch. |
| `demo/` | Demo hệ thống bằng Icarus Verilog thuần: `in_8x8.hex`, `exp_8x8.hex` (do SciPy tính sẵn) và `filelist.f` (danh sách file RTL và `tb_top.v`) |
| `input/` | 38 file `.hex` đầu vào cục bộ, gồm ảnh SAR, ảnh không vuông, nhiều khung, đa lane/stall và các ca biên. Thư mục này không có trong bản clone sạch. |
| `output/` | 2 file `.hex` kết quả cục bộ và `README.md`. |
| `output_test/` | 22 file `.hex` kết quả cục bộ sau khi chạy Verilog. |
| `results/` | Kết quả thô (`exp_*.json`) và các bảng đã sinh (`tables.md`) |
| `Do_an_SIMD_Verilog.pdf`, `.docx` | Báo cáo (bản PDF và bản Word), lề trái 3,5 cm để đóng gáy |
| `Do_an_SIMD_Verilog_can_giua.pdf`, `.docx` | Cùng nội dung, lề trái và phải bằng nhau (3,0 cm) |

Kho không chứa `danh_gia_sar.py`, `prepare_sar_data.py`, `report_tools/`, `input/`, `output/` và `output_test/`. Các lệnh dùng những tệp này không chạy được từ bản clone sạch.

Module `top` có ba tham số: `P` (số lane), `W` và `H` (kích thước ảnh), với `W` chia hết cho `P`. Đầu vào `in_pixels` rộng 8·P bit, mỗi chu kỳ có `in_valid = 1` là một từ gồm P pixel liên tiếp của một dòng ảnh. Đầu vào `op_mode` (1 bit, đi kèm từng từ) chọn phép lọc cho từ đó: 0 lọc trung bình, 1 lọc Gaussian; chỉ nên đổi giữa các khung ảnh, không đổi giữa một khung. Đầu ra `out_valid[s]` báo lane `s` có pixel hợp lệ; ảnh ra có kích thước (W−2)×(H−2) theo thứ tự từng dòng.

## Yêu cầu

- [Icarus Verilog](https://steveicarus.github.io/iverilog/) có `iverilog` và `vvp` trong `PATH`. Nhóm đã chạy với bản 14.0 (devel) trên Windows 11, các bản khác chưa thử.
- Python với NumPy, SciPy, Matplotlib và Pillow (trong `requirements.txt`). Nhóm đã chạy với Python 3.12.9, NumPy 2.3.4, SciPy 1.16.2 và Pillow 11.3.0.
- Trên Linux hoặc macOS, dùng `python3` thay cho `python` trong các lệnh dưới đây nếu máy không có lệnh `python`.

Cài thư viện Python:

```bash
pip install -r requirements.txt
```

Trên Ubuntu hoặc Debian, cài Icarus Verilog bằng:

```bash
sudo apt install iverilog
```

## Bắt đầu nhanh

Chạy tất cả lệnh ở thư mục gốc của kho mã.

```bash
git clone https://github.com/latdat/Kien_truc_may_tinh_test.git
cd Kien_truc_may_tinh_test
pip install -r requirements.txt
```

Tạo thư mục `build/` một lần (thư mục này không nằm trong kho; các script Python tự tạo, nhưng lệnh `iverilog -o build/...` gõ trực tiếp thì không):

```bash
mkdir build
```

Chi tiết lệnh chạy cho từng tình huống xem ở mục **Hướng dẫn demo theo từng trường hợp** bên dưới.

## Hướng dẫn demo theo từng trường hợp

Tất cả lệnh chạy ở thư mục gốc của kho mã (đã có thư mục `build/`). Trên Windows PowerShell, các cờ `-P` của `iverilog` **bắt buộc bọc trong ngoặc kép** (ví dụ `"-Ptb_top.P=4"`) để PowerShell không tách dấu chấm `.`; trên bash/CMD dùng được cả hai cách.

### Trường hợp 1: Demo toàn hệ thống thuần Verilog trên ảnh mẫu 8×8 (`demo/`, kịch bản Slide 6.1)

Ảnh `demo/in_8x8.hex` gồm **2 khung `8×8` nối tiếp** (128 dòng, có một pixel `255` tại `(3, 3)`). Dùng `F=2` (2 khung) và mặt nạ bit `OPS=2` (nhị phân `10`: khung `0` lọc trung bình, khung `1` lọc Gaussian):

```powershell
# 1. Biên dịch 8 module RTL và tb_top.v
iverilog -g2012 "-Ptb_top.P=4" "-Ptb_top.W=8" "-Ptb_top.H=8" "-Ptb_top.F=2" "-Ptb_top.OPS=2" -c demo/filelist.f -o build/demo.vvp

# 2. Chạy mô phỏng, tự so với ảnh chuẩn và ghi kết quả ra build/demo_out.hex
vvp build/demo.vvp +in=demo/in_8x8.hex +out=build/demo_out.hex +exp=demo/exp_8x8.hex

# 3. Đối chiếu từng byte đầu ra (bash dùng: diff build/demo_out.hex demo/exp_8x8.hex)
fc.exe build\demo_out.hex demo\exp_8x8.hex
```

- **Kết quả mong đợi:**
  - Bước 2 in dòng `RESULT`: `nout=72 extra=0 sc_err=0 latency=10 total=38`. *(Nếu có dòng `ERROR` về `$readmemh` là sai đường dẫn file, không đọc `sc_err`.)*
  - Bước 3 in `no differences encountered`.
- **Xem dạng sóng trên GTKWave:** thêm `+vcd=build/demo.vcd` vào cuối lệnh `vvp` ở Bước 2.
- **Mở xem ảnh từ file `.hex` của `demo/` bằng `scripts/xem_hex.py`:** Vì mỗi file chứa **2 khung** (`128` pixel vào và `72` pixel ra, không phải số chính phương 1 khung), cần truyền rõ `--w`, `--h` và `--frame`:

```powershell
python scripts/xem_hex.py demo/in_8x8.hex --w 8 --h 8 --frame 0
python scripts/xem_hex.py build/demo_out.hex --w 6 --h 6 --frame 0   # khung 0: lọc trung bình
python scripts/xem_hex.py build/demo_out.hex --w 6 --h 6 --frame 1   # khung 1: lọc Gaussian
```

### Trường hợp 2: Demo chạy Verilog từ `input/` ra `output/` (đầy đủ các tình huống từ ảnh SAR thật)

Phần này dùng các tệp cục bộ trong `input/` và `output/`, không có trong bản clone sạch. Các ảnh SAR được chuẩn bị bằng `scripts/prepare_sar_data.py`, script này yêu cầu cả hai tùy chọn `--hanoi` và `--coast`; mã sản phẩm trong docstring là `S1D_IW_GRDH_1SDV_20260807T110536_20260807T110601_004019_0074F3_4E0D` và `S1D_IW_GRDH_1SDV_20260726T110510_20260726T110535_003844_006ED6_C179`.

Các file được đặt tên gọn theo quy ước `<stt>_<loai_ca>_<kich_thuoc>.hex` (`hn`: Hà Nội, `ss`: Sầm Sơn, `rect`: không vuông, `2f`/`3f`: nhiều khung, `edge`: ca biên).

#### Bảng so sánh dữ liệu đầu vào (`input/`) và đầu ra (`output/`)

Mọi file đầu ra đều được sinh trực tiếp từ `iverilog` + `vvp` và đối chiếu với ảnh chuẩn SciPy cho **`0` pixel sai** và **`extra = 0`**:

| Ca | File `input/` | Cấu hình chạy (`P, W×H, F, OPS`) | File `output/` | Đầu ra (`nout`) | Độ trễ (`L_P`) | Tổng chu kỳ (`T_P`) | Sai vs SciPy |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 01a | `01_hn_256.hex` | `P=4`, `256×256`, `F=1`, `OPS=0` (Mean) | `01_hn_254_mean.hex` | `254×254` (`64.516`) | `134` | `16.390` | `0` |
| 01b | `01_hn_256.hex` | `P=4`, `256×256`, `F=1`, `OPS=1` (Gauss) | `01_hn_254_gauss.hex` | `254×254` (`64.516`) | `134` | `16.390` | `0` |
| 02a | `02_hn_512.hex` | `P=4`, `512×512`, `F=1`, `OPS=0` (Mean) | `02_hn_510_mean.hex` | `510×510` (`260.100`) | `262` | `65.542` | `0` |
| 02b | `02_hn_512.hex` | `P=4`, `512×512`, `F=1`, `OPS=1` (Gauss) | `02_hn_510_gauss.hex` | `510×510` (`260.100`) | `262` | `65.542` | `0` |
| 03a | `03_ss_256.hex` | `P=4`, `256×256`, `F=1`, `OPS=0` (Mean) | `03_ss_254_mean.hex` | `254×254` (`64.516`) | `134` | `16.390` | `0` |
| 03b | `03_ss_256.hex` | `P=4`, `256×256`, `F=1`, `OPS=1` (Gauss) | `03_ss_254_gauss.hex` | `254×254` (`64.516`) | `134` | `16.390` | `0` |
| 04a | `04_ss_512.hex` | `P=4`, `512×512`, `F=1`, `OPS=0` (Mean) | `04_ss_510_mean.hex` | `510×510` (`260.100`) | `262` | `65.542` | `0` |
| 04b | `04_ss_512.hex` | `P=4`, `512×512`, `F=1`, `OPS=1` (Gauss) | `04_ss_510_gauss.hex` | `510×510` (`260.100`) | `262` | `65.542` | `0` |
| 05 | `05_rect_256x128.hex` | `P=4`, `256×128`, `F=1`, `OPS=0` (ngang) | `05_rect_254x126.hex` | `254×126` (`32.004`) | `134` | `8.198` | `0` |
| 06 | `06_rect_128x256.hex` | `P=4`, `128×256`, `F=1`, `OPS=0` (dọc) | `06_rect_126x254.hex` | `126×254` (`32.004`) | `70` | `8.198` | `0` |
| 07 | `07_rect_48x20.hex` | `P=4`, `48×20`, `F=1`, `OPS=0` | `07_rect_46x18.hex` | `46×18` (`828`) | `30` | `246` | `0` |
| 08 | `08_2f_hn_256.hex` | `P=4`, `256×256`, `F=2`, `OPS=2` (Mean→Gauss) | `08_2f_hn_254_ops2.hex` | `2×(254×254)` (`129.032`) | `134` | `32.774` | `0` |
| 09 | `09_2f_hn_ss_256.hex` | `P=4`, `256×256`, `F=2`, `OPS=0` (2 cảnh) | `09_2f_hn_ss_254.hex` | `2×(254×254)` (`129.032`) | `134` | `32.774` | `0` |
| 10 | `10_3f_128x64.hex` | `P=4`, `128×64`, `F=3`, `OPS=2` (M→G→M) | `10_3f_126x62_ops2.hex` | `3×(126×62)` (`23.436`) | `70` | `6.150` | `0` |
| 11a | `11_64x64.hex` | `P=1`, `64×64`, `F=1`, `OPS=0` | `11_62_p1.hex` | `62×62` (`3.844`) | `136` | `4.102` | `0` |
| 11b | `11_64x64.hex` | `P=2`, `64×64`, `F=1`, `OPS=0` | `11_62_p2.hex` | `62×62` (`3.844`) | `71` | `2.054` | `0` |
| 11c | `11_64x64.hex` | `P=4`, `64×64`, `F=1`, `OPS=0` | `11_62_p4.hex` | `62×62` (`3.844`) | `38` | `1.030` | `0` |
| 11d | `11_64x64.hex` | `P=8`, `64×64`, `F=1`, `OPS=0` | `11_62_p8.hex` | `62×62` (`3.844`) | `22` | `518` | `0` |
| 11e | `11_64x64.hex` | `P=4`, `64×64`, `B=2`, `STALL=30` | `11_62_b2_s30.hex` | `62×62` (`3.844`) | `97` | `2.864` | `0` |
| 12 | `12_edge_3x3.hex` | `P=1`, `3×3`, `F=1`, `OPS=0` (nhỏ nhất) | `12_edge_1x1.hex` | `1×1` (`1`) | `14` | `15` | `0` |
| 13 | `13_edge_4x4.hex` | `P=4`, `4×4`, `F=1`, `OPS=0` (`W = P`) | `13_edge_2x2.hex` | `2×2` (`4`) | `8` | `10` | `0` |
| 14 | `14_edge_4x2.hex` | `P=4`, `4×2`, `F=1`, `OPS=0` (`H < 3`) | `14_edge_0x0.hex` | rỗng (`0`) | — | — | `0` |

#### Lệnh mẫu theo từng nhóm ca

```powershell
# 2A. Ảnh vuông đơn khung (Mean OPS=0 và Gaussian OPS=1)
iverilog -g2012 "-Ptb_top.P=4" "-Ptb_top.W=256" "-Ptb_top.H=256" "-Ptb_top.F=1" "-Ptb_top.OPS=0" -c demo/filelist.f -o build/sar256.vvp
vvp build/sar256.vvp +in=input/01_hn_256.hex +out=output/01_hn_254_mean.hex
python scripts/xem_hex.py output/01_hn_254_mean.hex

iverilog -g2012 "-Ptb_top.P=4" "-Ptb_top.W=256" "-Ptb_top.H=256" "-Ptb_top.F=1" "-Ptb_top.OPS=1" -c demo/filelist.f -o build/sar256_g.vvp
vvp build/sar256_g.vvp +in=input/01_hn_256.hex +out=output/01_hn_254_gauss.hex
python scripts/xem_hex.py output/01_hn_254_gauss.hex

# 2B. Ảnh không vuông (truyền --w, --h khi mở)
iverilog -g2012 "-Ptb_top.P=4" "-Ptb_top.W=256" "-Ptb_top.H=128" "-Ptb_top.F=1" "-Ptb_top.OPS=0" -c demo/filelist.f -o build/rect_h.vvp
vvp build/rect_h.vvp +in=input/05_rect_256x128.hex +out=output/05_rect_254x126.hex
python scripts/xem_hex.py output/05_rect_254x126.hex --w 254 --h 126

# 2C. Nhiều khung liên tiếp (truyền --w, --h, --frame khi mở)
iverilog -g2012 "-Ptb_top.P=4" "-Ptb_top.W=256" "-Ptb_top.H=256" "-Ptb_top.F=2" "-Ptb_top.OPS=2" -c demo/filelist.f -o build/f2.vvp
vvp build/f2.vvp +in=input/08_2f_hn_256.hex +out=output/08_2f_hn_254_ops2.hex
python scripts/xem_hex.py output/08_2f_hn_254_ops2.hex --w 254 --h 254 --frame 0
python scripts/xem_hex.py output/08_2f_hn_254_ops2.hex --w 254 --h 254 --frame 1

# 2D. Băng thông thấp + ngắt quãng (B=2, STALL=30) và ca biên W = P = 4
iverilog -g2012 "-Ptb_top.P=4" "-Ptb_top.W=64" "-Ptb_top.H=64" "-Ptb_top.F=1" "-Ptb_top.B=2" "-Ptb_top.STALL=30" "-Ptb_top.OPS=0" -c demo/filelist.f -o build/stall.vvp
vvp build/stall.vvp +in=input/11_64x64.hex +out=output/11_62_b2_s30.hex
python scripts/xem_hex.py output/11_62_b2_s30.hex

iverilog -g2012 "-Ptb_top.P=4" "-Ptb_top.W=4" "-Ptb_top.H=4" "-Ptb_top.F=1" "-Ptb_top.OPS=0" -c demo/filelist.f -o build/edge4.vvp
vvp build/edge4.vvp +in=input/13_edge_4x4.hex +out=output/13_edge_2x2.hex
```

*(Lưu ý cho `scripts/xem_hex.py`: ảnh vuông 1 khung không cần `--w`, `--h`; ảnh chữ nhật hoặc nhiều khung luôn truyền `--w`, `--h`, `--frame`. Thêm `--save build/ten_anh.png` nếu muốn lưu thành file `.png`.)*

### Trường hợp 3: Kiểm chứng riêng từng khối tính toán (`tb_lane.v`, `tb_gauss.v`)

1. **Lane lọc trung bình (`rtl/simd_lane.v`)** — duyệt vét cạn toàn bộ `2296` giá trị tổng `0..2295` (kỳ vọng `LANE_TEST sums=2296 checked=2296 errors=0`):

```powershell
iverilog -g2012 -o build/lane.vvp rtl/pipe_reg.v rtl/simd_lane.v tb/tb_lane.v
vvp build/lane.vvp
```

2. **Lane lọc Gaussian (`rtl/gauss_lane.v`)** — kiểm từng vị trí pixel, ca toàn `255` và `4096` vector ngẫu nhiên (kỳ vọng `GAUSS_TEST cases=6401 checked=6401 errors=0`):

```powershell
iverilog -g2012 -o build/gauss.vvp rtl/pipe_reg.v rtl/gauss_lane.v tb/tb_gauss.v
vvp build/gauss.vvp
```

### Trường hợp 4: Demo đổi tham số nhanh và đối chiếu giá trị tính nhẩm (Python gọi Verilog)

1. **Thử thay đổi kích thước ảnh, số lane `P`, tốc độ cấp dữ liệu `B`, ngắt quãng `STALL` và phép lọc `--op 1`** (khi cấp thiếu hoặc ngắt quãng, cột công thức không còn áp dụng; `W` không chia hết cho `P` sẽ được bỏ qua):

```bash
python scripts/thu_tham_so.py --w 32 --h 16 --p 1 2 4 8
python scripts/thu_tham_so.py --w 32 --h 16 --p 4 --b 2
python scripts/thu_tham_so.py --w 32 --h 16 --p 4 --stall 30
python scripts/thu_tham_so.py --w 32 --h 16 --p 4 --op 1
```

2. **Nạp 4 đầu vào chọn tay và in ma trận so với giá trị tính nhẩm** (thêm `--op 1` cho lọc Gaussian):

```bash
python scripts/demo_dau_vao.py
python scripts/demo_dau_vao.py --op 1
```

## Chạy lại các thí nghiệm

`run_experiments.py` ghi kết quả vào `results/*.json`; không đối số thì chạy tất cả. Các thí nghiệm dùng P = 1, 2, 4, 8, và `exp_gauss` cũng chạy đủ bốn cấu hình này. Các tên thí nghiệm: `d` (đúng đắn), `ac` (số lane và kích thước ảnh), `e` (giới hạn cấp dữ liệu), `v` (nguồn ngắt quãng, nhiều khung), `m` (phép thử đối chứng, chèn 10 lỗi vào bản sao mã), `g` (ca biên: ảnh rất nhỏ, W = P, ảnh không có pixel ra), `ga` (lọc Gaussian, kể cả đổi chế độ giữa các khung).

```bash
python scripts/run_experiments.py
python scripts/run_experiments.py ac e
```

## Hạn chế

- Chỉ mô phỏng ở mức Verilog, chưa có số đo chu kỳ xung nhịp hay tài nguyên của mạch thật.
- Chỉ có hai phép lọc 3×3 (trung bình và Gaussian); hai khối tính luôn cùng chạy trong mỗi lane (số bộ cộng 16·P) và `op_mode` chỉ chọn đầu ra.
- Chiều rộng ảnh phải chia hết cho số lane.

## Giấy phép

Mã nguồn và tài liệu trong kho này dùng giấy phép MIT, xem file `LICENSE`.
