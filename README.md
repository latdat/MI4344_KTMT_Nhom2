# Bộ tăng tốc SIMD đa lane cho lọc ảnh 3×3 bằng Verilog

Đồ án cuối kỳ của Nhóm 2, học phần MI4344 - Kiến trúc máy tính (mã lớp 174382), Khoa Toán-Tin, Đại học Bách khoa Hà Nội.

Mạch lọc ảnh xám 8 bit bằng cửa sổ 3×3 với hai bộ lọc: trung bình (Mean) và Gaussian, chọn bằng tín hiệu `op_mode`. Mạch có P lane tính song song, mỗi chu kỳ nhận P pixel và xuất tối đa P pixel đã lọc. Mọi pixel ra được so với ảnh chuẩn tính bằng thư viện SciPy.

Thiết kế, cách kiểm chứng và phân tích kết quả được trình bày trong [báo cáo cuối kỳ](BaoCaoCK_Nhom2.pdf).

## Kết quả chính

Số liệu đo bằng mô phỏng trên ảnh 256×256, bộ lọc trung bình:

| Số lane | Tổng chu kỳ | Thông lượng (pixel/chu kỳ) | Hệ số tăng tốc |
| --- | --- | --- | --- |
| 1 | 65.542 | 0,992 | 1,000 |
| 2 | 32.774 | 1,984 | 2,000 |
| 4 | 16.390 | 3,969 | 3,999 |
| 8 | 8.198 | 7,938 | 7,995 |

- Cả hai bộ lọc cho 0 pixel sai trên mọi ảnh thử, ở cả 1, 2, 4 và 8 lane.
- Tổng số chu kỳ đúng bằng ⌈W·H/P⌉ + 6, trong đó 6 là số tầng thanh ghi từ đầu vào đến đầu ra.
- Khi nguồn chỉ cấp B pixel mỗi chu kỳ với B < P, thông lượng xấp xỉ B, nên thêm lane không làm mạch nhanh hơn.

Các bảng số liệu đầy đủ nằm ở [results/tables.md](results/tables.md).

## Cấu trúc thư mục

| Thư mục | Nội dung |
| --- | --- |
| `rtl/` | Mã Verilog của mạch: `top` nối toàn mạch, `line_buffer`, `controller` và `window_3x3` tạo cửa sổ 3×3, `simd_array` gồm P lane, `simd_lane` lọc trung bình, `gauss_lane` lọc Gaussian, `pipe_reg` là thanh ghi pipeline |
| `tb/` | Testbench của lane trung bình, lane Gaussian và toàn mạch |
| `demo/` | Ảnh vào và ảnh chuẩn có sẵn để chạy thử |
| `input/` | Bộ ảnh thử dạng `.hex`, mô tả ở [input/README.md](input/README.md) |
| `results/` | Số liệu các thí nghiệm trong báo cáo |
| `scripts/` | Chương trình Python tạo ảnh chuẩn và chạy lại các thí nghiệm |

## Cài đặt

Để chạy mạch chỉ cần [Icarus Verilog](https://steveicarus.github.io/iverilog/) (nhóm dùng bản 14.0 trên Windows 11). Trên Ubuntu hoặc Debian:

```bash
sudo apt install iverilog
```

Tải mã nguồn và tạo thư mục chứa kết quả chạy:

```bash
git clone https://github.com/latdat/MI4344_KTMT_Nhom2.git
cd MI4344_KTMT_Nhom2
mkdir build
```

Các lệnh dưới đây chạy ở thư mục gốc, dùng được cho cả PowerShell và bash.

## Chạy thử

### 1. Kiểm từng lane

Lane trung bình, thử toàn bộ 2.296 giá trị tổng có thể có của 9 pixel:

```bash
iverilog -g2012 -o build/lane.vvp rtl/pipe_reg.v rtl/simd_lane.v tb/tb_lane.v
vvp build/lane.vvp
```

Lane Gaussian, thử 6.401 cửa sổ 3×3:

```bash
iverilog -g2012 -o build/gauss.vvp rtl/pipe_reg.v rtl/gauss_lane.v tb/tb_gauss.v
vvp build/gauss.vvp
```

Kết quả đúng khi dòng in ra có `errors=0`.

### 2. Toàn mạch trên ảnh 8×8

Hai khung ảnh 8×8 đi liên tiếp qua mạch 4 lane, khung đầu lọc trung bình, khung sau lọc Gaussian:

```bash
iverilog -g2012 "-Ptb_top.P=4" "-Ptb_top.W=8" "-Ptb_top.H=8" "-Ptb_top.F=2" "-Ptb_top.OPS=2" -c demo/filelist.f -o build/demo.vvp
vvp build/demo.vvp +in=demo/in_8x8.hex +exp=demo/exp_8x8.hex +out=build/out_8x8.hex
```

Kết quả mong đợi: `nout=72 extra=0 sc_err=0 ... latency=10 total=38`.

### 3. Toàn mạch trên ảnh vệ tinh 256×256

Cùng một ảnh radar Sentinel-1 khu vực Hà Nội, lần lượt lọc trung bình rồi lọc Gaussian:

```bash
iverilog -g2012 "-Ptb_top.P=4" "-Ptb_top.W=256" "-Ptb_top.H=256" "-Ptb_top.F=2" "-Ptb_top.OPS=2" -c demo/filelist.f -o build/hanoi.vvp
vvp build/hanoi.vvp +in=input/08_2f_hn_256.hex +exp=demo/exp_hanoi_256.hex +out=build/out_hanoi.hex
```

Kết quả mong đợi: `nout=129032 extra=0 sc_err=0 ... latency=134 total=32774`.

### Cách đọc kết quả

| Đại lượng | Ý nghĩa |
| --- | --- |
| `nout` | Số pixel mạch xuất ra, bằng (W-2)·(H-2) cho mỗi khung |
| `extra` | Số pixel xuất thừa, phải bằng 0 |
| `sc_err` | Số pixel sai so với ảnh chuẩn, phải bằng 0 |
| `latency` | Số chu kỳ từ pixel vào đầu tiên đến pixel ra đầu tiên |
| `total` | Tổng số chu kỳ xử lý |

Thêm `+vcd=build/wave.vcd` vào cuối lệnh `vvp` để ghi dạng sóng, rồi mở bằng GTKWave.

## Đổi tham số

Sửa các giá trị `-Ptb_top.<tên>=<giá trị>` trong lệnh `iverilog`:

| Tham số | Ý nghĩa |
| --- | --- |
| `P` | Số lane |
| `W`, `H` | Chiều rộng và chiều cao ảnh, `W` phải chia hết cho `P` |
| `F` | Số khung ảnh nối tiếp trong file vào |
| `OPS` | Bộ lọc của từng khung, mỗi bit ứng với một khung (0: trung bình, 1: Gaussian). Ví dụ `OPS=2` với hai khung là trung bình rồi Gaussian |
| `B` | Số pixel nguồn cấp mỗi chu kỳ, mặc định bằng `P` |
| `STALL` | Xác suất nguồn tạm ngừng ở mỗi chu kỳ, tính theo phần trăm, mặc định 0 |

Khi đổi `W`, `H`, `F` hoặc `OPS`, cần dùng ảnh vào và ảnh chuẩn tương ứng. Cách tạo ảnh chuẩn có ở [input/README.md](input/README.md).

## Chạy lại các thí nghiệm

Phần này cần thêm Python 3:

```bash
pip install -r requirements.txt
python scripts/run_experiments.py
```

Để chạy riêng một thí nghiệm, thêm tên của nó vào cuối lệnh, ví dụ `python scripts/run_experiments.py ac`. Kết quả ghi đè lên file tương ứng trong `results/`.

| Tên | Thí nghiệm | File kết quả |
| --- | --- | --- |
| `d` | Kiểm từng ảnh với bộ lọc trung bình | `exp_d.json` |
| `ac` | Thay đổi số lane và kích thước ảnh | `exp_ac.json` |
| `e` | Giới hạn tốc độ cấp dữ liệu | `exp_e.json` |
| `v` | Nguồn ngắt quãng, nhiều khung liên tiếp | `exp_v.json` |
| `g` | Ca biên: ảnh rất nhỏ, ảnh rộng bằng số lane | `exp_g.json` |
| `ga` | Bộ lọc Gaussian và đổi bộ lọc giữa các khung | `exp_gauss.json` |
| `m` | Chèn 10 lỗi vào mạch để thử khả năng phát hiện lỗi của testbench | `exp_m.json` |

Chương trình chạy trên ảnh giả lập. Số liệu trên ảnh Sentinel-1 đã có sẵn trong `results/`.

## Hạn chế

- Thiết kế mới dừng ở mô phỏng, chưa tổng hợp lên phần cứng nên chưa có tần số và tài nguyên thực tế. Các so sánh hiệu năng tính theo số chu kỳ.
- Ảnh ra nhỏ hơn ảnh vào 2 pixel mỗi chiều vì mạch không xử lý viền.
- Bộ lọc chỉ đổi giữa hai khung ảnh, không đổi trong cùng một khung.

## Giấy phép

Mã nguồn dùng giấy phép MIT, xem file [LICENSE](LICENSE).
