# PUMix | Kiểm tra 38 phép so sánh trong Bảng 1, 2 và 5

**Mục đích** là tìm những hàng cần truy lại dữ liệu gốc. Không dùng các giá trị p suy ra dưới đây để thay số trong bài. Dòng nguồn tính theo bản main_text_new_v2.tex được gửi ngày 22/12/2026, bỏ qua nội dung đã comment.

## Đọc kết quả

Nếu mỗi bệnh nhân ACDC cho một cặp Dice (n = 20) và mỗi ca Synapse cho một cặp (n = 12), có **21/38 hàng** có p được báo cáo nhỏ hơn mức có thể đạt được theo phép kiểm mô tả trong bài, kể cả khi tính đến làm tròn. Trong số đó có 16 hàng ở Bảng 1, 2 hàng ở Bảng 2 và 3 hàng ACDC ở Bảng 5. Đây là kết luận **có điều kiện**. §4.2 ghi per-volume, trong khi chú thích violin ghi patient-level. Một ca có thể có nhiều volume.

- Với hiệu ghép cặp D, dùng d_z = mean(D)/SD(D), SD mẫu, t = d_z × √n và bậc tự do n − 1. Cột p thô suy ra dùng kiểm định t hai phía từ d_z đã làm tròn. Holm không thể giảm p thô.
- **Rà lại** khi p thô nhỏ nhất suy từ d_z + 0,005 vẫn lớn hơn p in cộng nửa đơn vị ở chữ số cuối. **Chưa loại trừ** chỉ cho biết hàng đó qua điều kiện cần. Phép kiểm này không xác nhận số đã đúng hoặc CI có cùng nguồn.
- **ACDC.** [ACDC có hai pha ED và ES](https://www.creatis.insa-lyon.fr/Challenge/acdc/). Với giả thuyết 40 volume và Holm riêng theo từng mức nhãn (8 đối chứng) hoặc từng dataset trong Bảng 5 (3 đối chứng), 16/19 hàng ACDC nằm trong khoảng có thể giải thích bằng làm tròn từng hàng. Đây là gợi ý để tìm log, không xác nhận cách tính. Nếu ED/ES cùng bệnh nhân, gộp trước khi kiểm định hoặc dùng mô hình có xét phụ thuộc trong bệnh nhân.
- **Synapse.** Xem ngay dòng 1141, đối chứng MC-net, 50% nhãn. Ngay cả trước hiệu chỉnh, d_z = 0,62 với 12 cặp cho p khoảng 0,05486. Cần kiểm tra ghép đúng cột, đúng run, đúng số thập phân và đúng số ca. Không thể kết luận trường nào sai từ bảng.
- Kiểm tra bổ sung theo nhóm Holm 8 phương pháp riêng trong mỗi mức nhãn Synapse, n = 12. Ở mức 10%, cả 8 hàng qua kiểm tra khoảng làm tròn từng hàng. Ở mức 50%, cả 8 hàng đều nằm ngoài khoảng nếu giữ nguyên toàn bộ d_z được in. Một lỗi ở một hàng có thể ảnh hưởng xếp hạng và hiệu chỉnh của nhiều hàng. Cần tính lại cả nhóm từ dữ liệu gốc.

## Tra theo dòng LaTeX

Trong Bảng 1 và 2, so sánh PUMix với từng đối chứng. Trong Bảng 5, so sánh mỗi biến thể với baseline theo chú thích gốc. Ký hiệu +SPCL được giữ theo bản thảo để tra cứu.

### Bảng 1 · ACDC 5% · n giả định 20

| Phương pháp | Dòng | d_z | p in trong bài | p thô suy ra | Kiểm tra tối thiểu |
|---|---:|---:|---:|---:|---|
| UA-MT | 867 | 0.97 | 2.1e-6 | 0.000354367 | **Rà lại** |
| SASSnet | 872 | 1.03 | 8.2e-7 | 0.000192696 | **Rà lại** |
| DTC | 877 | 0.85 | 1.5e-5 | 0.00120615 | **Rà lại** |
| URPC | 882 | 0.99 | 1.6e-6 | 0.000289125 | **Rà lại** |
| MC-net | 887 | 0.81 | 2.2e-5 | 0.00181347 | **Rà lại** |
| SS-net | 892 | 0.86 | 1.5e-5 | 0.00108908 | **Rà lại** |
| CPS | 897 | 0.73 | 0.0004 | 0.00407711 | **Rà lại** |
| BCP | 902 | 0.51 | 0.0027 | 0.0342737 | **Rà lại** |

### Bảng 1 · ACDC 10% · n giả định 20

| Phương pháp | Dòng | d_z | p in trong bài | p thô suy ra | Kiểm tra tối thiểu |
|---|---:|---:|---:|---:|---|
| UA-MT | 923 | 0.65 | 0.0004 | 0.00904077 | **Rà lại** |
| SASSnet | 928 | 0.88 | 8.0e-6 | 0.000887862 | **Rà lại** |
| DTC | 933 | 0.92 | 4.5e-6 | 0.000590072 | **Rà lại** |
| URPC | 938 | 0.96 | 3.0e-6 | 0.000392365 | **Rà lại** |
| MC-net | 943 | 0.93 | 4.5e-6 | 0.000532806 | **Rà lại** |
| SS-net | 948 | 0.81 | 2.4e-5 | 0.00181347 | **Rà lại** |
| CPS | 953 | 0.98 | 1.9e-6 | 0.000320074 | **Rà lại** |
| BCP | 958 | 0.46 | 0.0063 | 0.0536604 | **Rà lại** |

### Bảng 2 · Synapse 10% · n giả định 12

| Phương pháp | Dòng | d_z | p in trong bài | p thô suy ra | Kiểm tra tối thiểu |
|---|---:|---:|---:|---:|---|
| UA-MT | 1065 | 1.30 | 0.0035 | 0.000896279 | Chưa loại trừ |
| SASSnet | 1070 | 1.78 | 0.0005 | 7.0451e-05 | Chưa loại trừ |
| DTC | 1075 | 1.30 | 0.0036 | 0.000896279 | Chưa loại trừ |
| URPC | 1080 | 1.53 | 0.0015 | 0.000252382 | Chưa loại trừ |
| MC-net | 1085 | 1.85 | 0.0004 | 5.02064e-05 | Chưa loại trừ |
| SS-net | 1090 | 1.05 | 0.0039 | 0.00390643 | Chưa loại trừ |
| CPS | 1095 | 1.37 | 0.0029 | 0.000603747 | Chưa loại trừ |
| BCP | 1100 | 1.28 | 0.0036 | 0.00100486 | Chưa loại trừ |

### Bảng 2 · Synapse 50% · n giả định 12

| Phương pháp | Dòng | d_z | p in trong bài | p thô suy ra | Kiểm tra tối thiểu |
|---|---:|---:|---:|---:|---|
| UA-MT | 1121 | 0.55 | 0.0800 | 0.0832067 | **Rà lại** |
| SASSnet | 1126 | 1.37 | 0.0025 | 0.000603747 | Chưa loại trừ |
| DTC | 1131 | 1.76 | 0.0004 | 7.77243e-05 | Chưa loại trừ |
| URPC | 1136 | 2.22 | 6.5e-5 | 9.48885e-06 | Chưa loại trừ |
| MC-net | 1141 | 0.62 | 1.5e-5 | 0.0548619 | **Rà lại** |
| SS-net | 1146 | 2.02 | 0.0001 | 2.27706e-05 | Chưa loại trừ |
| CPS | 1151 | 0.68 | 0.0749 | 0.0381095 | Chưa loại trừ |
| BCP | 1156 | 1.23 | 0.0039 | 0.0013411 | Chưa loại trừ |

### Bảng 5 · ACDC ablation · n giả định 20

| Phương pháp | Dòng | d_z | p in trong bài | p thô suy ra | Kiểm tra tối thiểu |
|---|---:|---:|---:|---:|---|
| +AUPM | 1634 | 0.54 | 0.0028 | 0.0259834 | **Rà lại** |
| +SPCL | 1643 | 0.33 | 0.044 | 0.156377 | **Rà lại** |
| Full | 1652 | 0.79 | 3.8e-5 | 0.0022225 | **Rà lại** |

### Bảng 5 · Synapse ablation · n giả định 12

| Phương pháp | Dòng | d_z | p in trong bài | p thô suy ra | Kiểm tra tối thiểu |
|---|---:|---:|---:|---:|---|
| +AUPM | 1677 | 0.97 | 0.0065 | 0.00636188 | Chưa loại trừ |
| +SPCL | 1686 | 1.44 | 0.0008 | 0.000410026 | Chưa loại trừ |
| Full | 1695 | 1.66 | 0.0004 | 0.000128294 | Chưa loại trừ |

## Tính lại để nộp

1. Khớp ID bệnh nhân, pha, lớp, tập nhãn, seed và checkpoint giữa hai phương pháp. Báo số cặp hợp lệ, cách xử lý cấu trúc vắng mặt và các ca bị thiếu.
2. Chọn trước cách gộp lớp và pha. Ví dụ, với mục tiêu là hiệu trung bình trên bệnh nhân cho các seed đã chạy, tính Dice mỗi lớp trên từng volume, gộp theo pha và bệnh nhân, sau đó lấy trung bình theo seed trong từng bệnh nhân. Tạo một hiệu duy nhất cho mỗi bệnh nhân. Báo độ lệch chuẩn giữa các lần huấn luyện riêng. CI theo bệnh nhân khi đó có điều kiện trên các lần huấn luyện này.
3. Từ cùng vector hiệu, xuất ΔDice theo điểm phần trăm, CI bootstrap ghép cặp theo bệnh nhân, d_z, p thô và p Holm theo nhóm so sánh đã định. Ghi số lần bootstrap, seed, loại CI và kiểm tra phân phối hiệu. Với n nhỏ, trình bày các điểm dữ liệu để lộ ngoại lệ. Nếu kiểm định t không thích hợp thì chọn cách kiểm định có giả định phù hợp và sửa phần mô tả.
4. Tạo bảng, biểu đồ và các con số trong đoạn văn bằng cùng một script. Bài cần nêu rõ CI có hiệu chỉnh đa so sánh hay chỉ là CI riêng lẻ.

