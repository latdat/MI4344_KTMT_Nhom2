# Bảng số liệu thí nghiệm

Lỗi tự kiểm là số pixel sai do testbench Verilog đếm, pixel sai là số đếm khi so lại ảnh ra với ảnh chuẩn.

### Tính đúng đắn theo số lane

| Số lane | Lượt chạy, lọc trung bình | Pixel kiểm tra | Pixel sai | Lượt chạy, lọc Gaussian | Pixel kiểm tra | Pixel sai |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | 20 | 841.424 | 0 | 16 | 826.048 | 0 |
| 2 | 20 | 841.424 | 0 | 16 | 826.048 | 0 |
| 4 | 21 | 849.112 | 0 | 17 | 837.580 | 0 |
| 8 | 21 | 849.112 | 0 | 16 | 826.048 | 0 |
| Tổng | 82 | 3.381.072 | 0 | 65 | 3.315.724 | 0 |

Các lượt Gaussian tính cả những lượt đổi bộ lọc giữa các khung (trung bình, Gaussian, trung bình).

### Kết quả trên từng ảnh

Bốn số trong mỗi ô sai khác ứng với 1, 2, 4 và 8 lane.

| Ảnh | Kích thước | Số pixel ra | Pixel sai, lọc trung bình | Pixel sai, lọc Gaussian |
| --- | --- | --- | --- | --- |
| Dốc sáng | 64×64 | 3.844 | 0 / 0 / 0 / 0 | 0 / 0 / 0 / 0 |
| Bàn cờ | 64×64 | 3.844 | 0 / 0 / 0 / 0 | 0 / 0 / 0 / 0 |
| Nhiễu | 64×64 | 3.844 | 0 / 0 / 0 / 0 | 0 / 0 / 0 / 0 |
| Toàn 0 | 64×64 | 3.844 | 0 / 0 / 0 / 0 | 0 / 0 / 0 / 0 |
| Toàn 255 | 64×64 | 3.844 | 0 / 0 / 0 / 0 | 0 / 0 / 0 / 0 |
| Nhiễu | 256×256 | 64.516 | 0 / 0 / 0 / 0 | 0 / 0 / 0 / 0 |
| Dốc sáng | 48×20 | 828 | 0 / 0 / 0 / 0 | 0 / 0 / 0 / 0 |
| Nhiễu | 48×20 | 828 | 0 / 0 / 0 / 0 | 0 / 0 / 0 / 0 |
| Nền nhân nhiễu | 64×64 | 3.844 | 0 / 0 / 0 / 0 | 0 / 0 / 0 / 0 |
| Nền nhân nhiễu | 256×256 | 64.516 | 0 / 0 / 0 / 0 | 0 / 0 / 0 / 0 |
| Sentinel-1 Hà Nội | 256×256 | 64.516 | 0 / 0 / 0 / 0 | 0 / 0 / 0 / 0 |
| Sentinel-1 Hà Nội | 512×512 | 260.100 | 0 / 0 / 0 / 0 | 0 / 0 / 0 / 0 |
| Sentinel-1 Sầm Sơn | 256×256 | 64.516 | 0 / 0 / 0 / 0 | 0 / 0 / 0 / 0 |
| Sentinel-1 Sầm Sơn | 512×512 | 260.100 | 0 / 0 / 0 / 0 | 0 / 0 / 0 / 0 |

### Hiệu năng theo số lane, ảnh 256×256

| Số lane | Độ trễ (chu kỳ) | Tổng chu kỳ | Mô hình ⌈WH/P⌉+6 | Pixel/chu kỳ (ổn định) | Chu kỳ/pixel | Hệ số tăng tốc | Mức lý tưởng | Hiệu suất song song |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | 520 | 65.542 | 65.542 | 0,992 | 1,0159 | 1,000 | 1 | 100,00% |
| 2 | 263 | 32.774 | 32.774 | 1,984 | 0,5080 | 2,000 | 2 | 99,99% |
| 4 | 134 | 16.390 | 16.390 | 3,969 | 0,2540 | 3,999 | 4 | 99,97% |
| 8 | 70 | 8.198 | 8.198 | 7,938 | 0,1271 | 7,995 | 8 | 99,94% |

### Ảnh hưởng của kích thước ảnh

| Kích thước ảnh | Chu kỳ (1 lane) | Chu kỳ (2 lane) | Chu kỳ (4 lane) | Chu kỳ (8 lane) | Chu kỳ/pixel (1 lane) | Chu kỳ/pixel (2 lane) | Chu kỳ/pixel (4 lane) | Chu kỳ/pixel (8 lane) |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 64×64 | 4.102 | 2.054 | 1.030 | 518 | 1,0671 | 0,5343 | 0,2680 | 0,1348 |
| 256×256 | 65.542 | 32.774 | 16.390 | 8.198 | 1,0159 | 0,5080 | 0,2540 | 0,1271 |
| 512×512 | 262.150 | 131.078 | 65.542 | 32.774 | 1,0079 | 0,5040 | 0,2520 | 0,1260 |
| 1024×1024 | 1.048.582 | 524.294 | 262.150 | 131.078 | 1,0039 | 0,5020 | 0,2510 | 0,1255 |

Hệ số tăng tốc so với một lane:

| Kích thước ảnh | 2 lane | 4 lane | 8 lane |
| --- | --- | --- | --- |
| 64×64 | 1,997 | 3,983 | 7,919 |
| 256×256 | 2,000 | 3,999 | 7,995 |
| 512×512 | 2,000 | 4,000 | 7,999 |
| 1024×1024 | 2,000 | 4,000 | 8,000 |

### Giới hạn tốc độ cấp dữ liệu, ảnh 256×256

| Số lane P | Pixel cấp mỗi chu kỳ B | Tổng chu kỳ | Pixel/chu kỳ (ổn định) | Số pixel sai |
| --- | --- | --- | --- | --- |
| 2 | 1 | 65.541 | 0,992 | 0 |
| 2 | 2 | 32.774 | 1,984 | 0 |
| 4 | 1 | 65.539 | 0,992 | 0 |
| 4 | 2 | 32.773 | 1,984 | 0 |
| 4 | 3 | 21.851 | 2,977 | 0 |
| 4 | 4 | 16.390 | 3,969 | 0 |
| 8 | 1 | 65.535 | 0,992 | 0 |
| 8 | 2 | 32.771 | 1,985 | 0 |
| 8 | 4 | 16.389 | 3,969 | 0 |
| 8 | 6 | 10.928 | 5,953 | 0 |
| 8 | 8 | 8.198 | 7,938 | 0 |

### Nguồn ngắt quãng và nhiều khung liên tiếp

Ảnh 64×64, bộ lọc trung bình. Mỗi chu kỳ, nguồn tạm ngừng cấp dữ liệu với xác suất ghi trong bảng.

| Điều kiện | Số lane | Số lần chạy | Pixel kiểm tra | Pixel sai | Lỗi tự kiểm | Pixel/chu kỳ (số pixel ra / tổng chu kỳ) |
| --- | --- | --- | --- | --- | --- | --- |
| Ngắt quãng, 30% | 1 | 2 | 7.688 | 0 | 0 | 0,67 |
| Ngắt quãng, 70% | 1 | 2 | 7.688 | 0 | 0 | 0,29 |
| Ngắt quãng, 30% | 2 | 2 | 7.688 | 0 | 0 | 1,34 |
| Ngắt quãng, 70% | 2 | 2 | 7.688 | 0 | 0 | 0,58 |
| Ngắt quãng, 30% | 4 | 2 | 7.688 | 0 | 0 | 2,64 |
| Ngắt quãng, 70% | 4 | 2 | 7.688 | 0 | 0 | 1,23 |
| Ngắt quãng, 30% | 8 | 2 | 7.688 | 0 | 0 | 5,24 |
| Ngắt quãng, 70% | 8 | 2 | 7.688 | 0 | 0 | 2,46 |
| Cấp chậm và ngắt quãng, 2 khung, 50%, B = 2 | 4 | 1 | 7.688 | 0 | 0 | 0,95 |
| Cấp chậm và ngắt quãng, 2 khung, 40%, B = 3 | 8 | 1 | 7.688 | 0 | 0 | 1,72 |
| 3 khung liên tiếp, 0% | 1 | 1 | 11.532 | 0 | 0 | 0,94 |
| 3 khung liên tiếp, 50% | 1 | 1 | 11.532 | 0 | 0 | 0,47 |
| 3 khung liên tiếp, 0% | 2 | 1 | 11.532 | 0 | 0 | 1,88 |
| 3 khung liên tiếp, 50% | 2 | 1 | 11.532 | 0 | 0 | 0,95 |
| 3 khung liên tiếp, 0% | 4 | 1 | 11.532 | 0 | 0 | 3,75 |
| 3 khung liên tiếp, 50% | 4 | 1 | 11.532 | 0 | 0 | 1,92 |
| 3 khung liên tiếp, 0% | 8 | 1 | 11.532 | 0 | 0 | 7,48 |
| 3 khung liên tiếp, 50% | 8 | 1 | 11.532 | 0 | 0 | 3,90 |

### Chèn lỗi vào mạch

Mỗi dòng là một lần sửa sai có chủ đích trong mã Verilog, chạy với P = 4 trên ảnh nhiễu 32×32. Testbench phát hiện cả 10 lỗi.

| Lỗi chèn vào | File | Pixel sai hoặc lệch số lượng | Lỗi tự kiểm | Pixel thừa |
| --- | --- | --- | --- | --- |
| Hằng số chia 7282 → 7281 | simd_lane.v | 111 | 111 | 0 |
| Mặt nạ cột: x ≥ 0 → x ≥ -1 | controller.v | lệch số lượng pixel ra | 888 | 30 |
| Mặt nạ dòng: r ≥ 2 → r ≥ 1 | controller.v | lệch số lượng pixel ra | 881 | 30 |
| Line buffer ngắn hơn 1 từ | top.v | 883 | 883 | 0 |
| Cửa sổ dịch sai một pixel | window_3x3.v | 406 | 406 | 0 |
| Lane đọc nhầm cột s+1 thay s+2 | simd_array.v | 869 | 869 | 0 |
| pipe_reg: valid luôn bằng 1 | pipe_reg.v | lệch số lượng pixel ra | 889 | 80 |
| Gaussian: tâm nhân 2 thay vì 4 | gauss_lane.v | 884 | 884 | 0 |
| Gaussian: dịch phải 3 thay vì 4 | gauss_lane.v | 900 | 900 | 0 |
| op_mode đến lệch 1 nhịp | simd_array.v | 8 | 8 | 0 |
