# Báo cáo kiểm tra phương pháp thống kê PUMix

## Trả lời về 40 volume

**40 volume có thể giải thích nhiều p đã in, nhưng chưa đủ để kết luận kiểm định trên 40 cặp là hợp lệ.** Nếu 40 volume là ED và ES của 20 bệnh nhân, hai pha trong cùng người có thể tương quan. Paired t-test trên 40 hiệu giả định các hiệu độc lập giữa các cặp. Với mục tiêu suy luận theo bệnh nhân, hãy gộp hai pha trong từng người rồi kiểm định 20 hiệu, hoặc dùng mô hình có xét cụm bệnh nhân. Có thể báo trung bình theo volume như một thống kê mô tả. Chỉ dùng 40 cặp độc lập khi xác minh được thiết kế và tính độc lập tương ứng.

## Kết luận

**Cách tính trong notebook đúng về công thức cơ bản của paired t-test và Cohen’s d_z nếu các cặp độc lập và được ghép đúng.** Chưa đủ bằng chứng xác nhận các giả định đó hoặc các số trong bài. ACDC lưu n = 40 volume, có nguy cơ đếm ED/ES của cùng bệnh nhân như các quan sát độc lập. Việc này có thể làm p quá nhỏ. Cần xác minh ID trước khi chọn n.

Các bảng dưới tính trực tiếp từ d_z in trong bản thảo và n giả định. Không dùng số thống kê lưu trong notebook làm chuẩn. Các số là giá trị xấp xỉ có điều kiện, chưa phải số thay thế để nộp bài. Tính hợp lý của kết quả đã lưu không xác nhận tính toàn vẹn của dữ liệu.

## Rà mã

- Các cell thống kê dùng hiệu PUMix − đối chứng, ttest_rel hai phía, d_z = mean(diff)/SD(diff, ddof=1). Công thức t = d_z × √n, df = n − 1 đúng khi SD hiệu khác 0. Dấu d_z theo chiều hiệu đã chọn.
- Holm được thực hiện trên p thô của 8 đối chứng trong mỗi lần gọi. Code cũng hiệu chỉnh Wilcoxon riêng. Cần xác định trước phép kiểm chính và nhóm giả thuyết. p Holm không nhỏ hơn p thô tương ứng.
- Bootstrap lấy mẫu lại vector hiệu theo volume, 10.000 lần, CI percentile 95% riêng lẻ. Cách này chỉ phù hợp với đơn vị độc lập đã chọn. Không thể suy CI bootstrap chính xác từ d_z và n.
- Mã ghép theo thứ tự volume đã sắp xếp và lọc hữu hạn theo từng cặp. Kiểm tra số lát chưa bảo đảm đúng bệnh nhân/pha. Cần đối chiếu ID, số cặp và ca thiếu. ACDC nên gộp ED/ES trong người nếu mục tiêu là hiệu trung bình theo bệnh nhân.
- Khi SD gần 0, mã gán d_z = 0. Nếu hiệu hằng khác 0, d_z không xác định hữu hạn. Cần báo trường hợp này riêng. Cũng cần chặn n < 2 và xem phân phối hiệu, ngoại lệ.
- Dice toàn tập gộp voxel khác trung bình Dice theo volume. Bảng, CI và kiểm định có thể đang mô tả các đại lượng khác nhau. Thống nhất cách gộp lớp và xử lý mask rỗng.
- Bốn notebook so sánh chính dùng PUMix làm tham chiếu. Hai notebook ablation bổ sung dùng baseline làm tham chiếu. Xem mục rà soát Bảng 5 bên dưới. Chưa xác nhận checkpoint tải thành công ở mọi lần chạy.

## Đọc số tính lại

p thô = xác suất hai phía của phân phối t với t = |d_z|√n. p Holm được tính từ toàn bộ nhóm, giả định 8 đối chứng ở Bảng 1–2 và 3 biến thể ở Bảng 5 cho mỗi dataset. Khoảng p Holm tính bằng cách cho từng d_z dao động ±0,005 do làm tròn rồi hiệu chỉnh cả nhóm. Các đầu mút là xấp xỉ. “Có thể” nghĩa là chưa loại trừ theo khoảng làm tròn, chưa chứng minh số đúng.

ACDC được kiểm tra với n = 20 và n = 40. n = 40 chỉ là kịch bản volume để dò nguồn sai khác. Khi gộp ED/ES theo bệnh nhân, d_z cũng phải tính lại từ vector mới. Giữ nguyên d_z và đổi n trong bảng chỉ phục vụ kiểm tra giả định. Nếu ED/ES cùng người, không dùng n = 40 như 40 bệnh nhân độc lập. Synapse dùng n = 12 theo giả định của tài liệu.

### Bảng 1 · ACDC 5% · n giả định 20

**Giả định n = 20**

| Đối chứng | Dòng | d_z in | p in | p thô suy ra | p Holm suy ra | Khoảng p Holm do làm tròn | So với p in |
|---|---:|---:|---:|---:|---:|---:|---|
| UA-MT | 867 | 0.97 | 2.1e-6 | 0.000354367 | 0.0021262 | 0.00202069–0.00223727 | **Không khớp** |
| SASSnet | 872 | 1.03 | 8.2e-7 | 0.000192696 | 0.00154157 | 0.00146553–0.00162161 | **Không khớp** |
| DTC | 877 | 0.85 | 1.5e-5 | 0.00120615 | 0.00544541 | 0.00517434–0.00573063 | **Không khớp** |
| URPC | 882 | 0.99 | 1.6e-6 | 0.000289125 | 0.00202388 | 0.00192361–0.00212942 | **Không khớp** |
| MC-net | 887 | 0.81 | 2.2e-5 | 0.00181347 | 0.00544541 | 0.00517434–0.00573063 | **Không khớp** |
| SS-net | 892 | 0.86 | 1.5e-5 | 0.00108908 | 0.00544541 | 0.00517434–0.00573063 | **Không khớp** |
| CPS | 897 | 0.73 | 0.0004 | 0.00407711 | 0.00815422 | 0.00775408–0.00857455 | **Không khớp** |
| BCP | 902 | 0.51 | 0.0027 | 0.0342737 | 0.0342737 | 0.0327405–0.0358729 | **Không khớp** |

**Giả định n = 40**

| Đối chứng | Dòng | d_z in | p in | p thô suy ra | p Holm suy ra | Khoảng p Holm do làm tròn | So với p in |
|---|---:|---:|---:|---:|---:|---:|---|
| UA-MT | 867 | 0.97 | 2.1e-6 | 3.36491e-07 | 2.01894e-06 | 1.82479e-06–2.23378e-06 | Có thể |
| SASSnet | 872 | 1.03 | 8.2e-7 | 1.0017e-07 | 8.01363e-07 | 7.24552e-07–8.86353e-07 | Có thể |
| DTC | 877 | 0.85 | 1.5e-5 | 3.80268e-06 | 1.55439e-05 | 1.40533e-05–1.71918e-05 | Có thể |
| URPC | 882 | 0.99 | 1.6e-6 | 2.24583e-07 | 1.57208e-06 | 1.42102e-06–1.73925e-06 | Có thể |
| MC-net | 887 | 0.81 | 2.2e-5 | 8.49229e-06 | 2.54769e-05 | 2.30482e-05–2.81591e-05 | **Không khớp** |
| SS-net | 892 | 0.86 | 1.5e-5 | 3.10879e-06 | 1.55439e-05 | 1.40533e-05–1.71918e-05 | Có thể |
| CPS | 897 | 0.73 | 0.0004 | 4.16057e-05 | 8.32114e-05 | 7.54139e-05–9.18017e-05 | **Không khớp** |
| BCP | 902 | 0.51 | 0.0027 | 0.00254608 | 0.00254608 | 0.00233358–0.00277688 | Có thể |

### Bảng 1 · ACDC 10% · n giả định 20

**Giả định n = 20**

| Đối chứng | Dòng | d_z in | p in | p thô suy ra | p Holm suy ra | Khoảng p Holm do làm tròn | So với p in |
|---|---:|---:|---:|---:|---:|---:|---|
| UA-MT | 923 | 0.65 | 0.0004 | 0.00904077 | 0.0180815 | 0.0172134–0.0189918 | **Không khớp** |
| SASSnet | 928 | 0.88 | 8.0e-6 | 0.000887862 | 0.00355145 | 0.0033746–0.00373755 | **Không khớp** |
| DTC | 933 | 0.92 | 4.5e-6 | 0.000590072 | 0.00319684 | 0.0030378–0.00336424 | **Không khớp** |
| URPC | 938 | 0.96 | 3.0e-6 | 0.000392365 | 0.00274656 | 0.00261015–0.00289014 | **Không khớp** |
| MC-net | 943 | 0.93 | 4.5e-6 | 0.000532806 | 0.00319684 | 0.0030378–0.00336424 | **Không khớp** |
| SS-net | 948 | 0.81 | 2.4e-5 | 0.00181347 | 0.00544042 | 0.00517038–0.00572444 | **Không khớp** |
| CPS | 953 | 0.98 | 1.9e-6 | 0.000320074 | 0.00256059 | 0.00243362–0.00269425 | **Không khớp** |
| BCP | 958 | 0.46 | 0.0063 | 0.0536604 | 0.0536604 | 0.0513494–0.0560647 | **Không khớp** |

**Giả định n = 40**

| Đối chứng | Dòng | d_z in | p in | p thô suy ra | p Holm suy ra | Khoảng p Holm do làm tròn | So với p in |
|---|---:|---:|---:|---:|---:|---:|---|
| UA-MT | 923 | 0.65 | 0.0004 | 0.000196249 | 0.000392498 | 0.000356756–0.000431724 | Có thể |
| SASSnet | 928 | 0.88 | 8.0e-6 | 2.07662e-06 | 8.30647e-06 | 7.50874e-06–9.18864e-06 | Có thể |
| DTC | 933 | 0.92 | 4.5e-6 | 9.25221e-07 | 4.62611e-06 | 4.18111e-06–5.11841e-06 | Có thể |
| URPC | 938 | 0.96 | 3.0e-6 | 4.11919e-07 | 2.88343e-06 | 2.60608e-06–3.19034e-06 | Có thể |
| MC-net | 943 | 0.93 | 4.5e-6 | 7.55777e-07 | 4.53466e-06 | 4.0984e-06–5.01733e-06 | Có thể |
| SS-net | 948 | 0.81 | 2.4e-5 | 8.49229e-06 | 2.54769e-05 | 2.30482e-05–2.81591e-05 | Có thể |
| CPS | 953 | 0.98 | 1.9e-6 | 2.7489e-07 | 2.19912e-06 | 1.98771e-06–2.43306e-06 | **Không khớp** |
| BCP | 958 | 0.46 | 0.0063 | 0.00595449 | 0.00595449 | 0.00547981–0.00646743 | Có thể |

### Bảng 2 · Synapse 10% · n giả định 12

**Giả định n = 12**

| Đối chứng | Dòng | d_z in | p in | p thô suy ra | p Holm suy ra | Khoảng p Holm do làm tròn | So với p in |
|---|---:|---:|---:|---:|---:|---:|---|
| UA-MT | 1065 | 1.30 | 0.0035 | 0.000896279 | 0.00358512 | 0.00348443–0.00368886 | Có thể |
| SASSnet | 1070 | 1.78 | 0.0005 | 7.0451e-05 | 0.000493157 | 0.00048124–0.000505389 | Có thể |
| DTC | 1075 | 1.30 | 0.0036 | 0.000896279 | 0.00358512 | 0.00348443–0.00368886 | Có thể |
| URPC | 1080 | 1.53 | 0.0015 | 0.000252382 | 0.00151429 | 0.00147461–0.00155511 | Có thể |
| MC-net | 1085 | 1.85 | 0.0004 | 5.02064e-05 | 0.000401651 | 0.000392167–0.000411382 | Có thể |
| SS-net | 1090 | 1.05 | 0.0039 | 0.00390643 | 0.00390643 | 0.00378998–0.00402656 | Có thể |
| CPS | 1095 | 1.37 | 0.0029 | 0.000603747 | 0.00301873 | 0.00293564–0.00310431 | Có thể |
| BCP | 1100 | 1.28 | 0.0036 | 0.00100486 | 0.00358512 | 0.00348443–0.00368886 | Có thể |

### Bảng 2 · Synapse 50% · n giả định 12

**Giả định n = 12**

| Đối chứng | Dòng | d_z in | p in | p thô suy ra | p Holm suy ra | Khoảng p Holm do làm tròn | So với p in |
|---|---:|---:|---:|---:|---:|---:|---|
| UA-MT | 1121 | 0.55 | 0.0800 | 0.0832067 | 0.114328 | 0.110884–0.117876 | **Không khớp** |
| SASSnet | 1126 | 1.37 | 0.0025 | 0.000603747 | 0.00301873 | 0.00293564–0.00310431 | **Không khớp** |
| DTC | 1131 | 1.76 | 0.0004 | 7.77243e-05 | 0.000466346 | 0.000455003–0.000477991 | **Không khớp** |
| URPC | 1136 | 2.22 | 6.5e-5 | 9.48885e-06 | 7.59108e-05 | 7.4321e-05–7.75372e-05 | **Không khớp** |
| MC-net | 1141 | 0.62 | 1.5e-5 | 0.0548619 | 0.114328 | 0.110884–0.117876 | **Không khớp** |
| SS-net | 1146 | 2.02 | 0.0001 | 2.27706e-05 | 0.000159394 | 0.000155834–0.000163042 | **Không khớp** |
| CPS | 1151 | 0.68 | 0.0749 | 0.0381095 | 0.114328 | 0.110884–0.117876 | **Không khớp** |
| BCP | 1156 | 1.23 | 0.0039 | 0.0013411 | 0.00536442 | 0.00521088–0.00552269 | **Không khớp** |

### Bảng 5 · ACDC ablation · n giả định 20

**Giả định n = 20**

| Đối chứng | Dòng | d_z in | p in | p thô suy ra | p Holm suy ra | Khoảng p Holm do làm tròn | So với p in |
|---|---:|---:|---:|---:|---:|---:|---|
| +AUPM | 1634 | 0.54 | 0.0028 | 0.0259834 | 0.0519667 | 0.0495968–0.054442 | **Không khớp** |
| +SPCL | 1643 | 0.33 | 0.044 | 0.156377 | 0.156377 | 0.150521–0.162419 | **Không khớp** |
| Full | 1652 | 0.79 | 3.8e-5 | 0.0022225 | 0.00666751 | 0.00633722–0.00701479 | **Không khớp** |

**Giả định n = 40**

| Đối chứng | Dòng | d_z in | p in | p thô suy ra | p Holm suy ra | Khoảng p Holm do làm tròn | So với p in |
|---|---:|---:|---:|---:|---:|---:|---|
| +AUPM | 1634 | 0.54 | 0.0028 | 0.00150101 | 0.00300202 | 0.00274553–0.00328134 | Có thể |
| +SPCL | 1643 | 0.33 | 0.044 | 0.0434625 | 0.0434625 | 0.0405366–0.046572 | Có thể |
| Full | 1652 | 0.79 | 3.8e-5 | 1.26673e-05 | 3.80019e-05 | 3.43914e-05–4.19874e-05 | Có thể |

### Bảng 5 · Synapse ablation · n giả định 12

**Giả định n = 12**

| Đối chứng | Dòng | d_z in | p in | p thô suy ra | p Holm suy ra | Khoảng p Holm do làm tròn | So với p in |
|---|---:|---:|---:|---:|---:|---:|---|
| +AUPM | 1677 | 0.97 | 0.0065 | 0.00636188 | 0.00636188 | 0.00616981–0.00656006 | Có thể |
| +SPCL | 1686 | 1.44 | 0.0008 | 0.000410026 | 0.000820051 | 0.000797949–0.000842801 | Có thể |
| Full | 1695 | 1.66 | 0.0004 | 0.000128294 | 0.000384881 | 0.000375208–0.000394819 | Có thể |

## Rà soát hai notebook ablation bổ sung

Đã đọc `experiments/p_value_ablation_ACDC.ipynb` và `experiments/p_value_ablation_Synapse.ipynb`. Cell 43 và 44 tương ứng tính từng biến thể trừ baseline, dùng paired t-test, Wilcoxon, bootstrap 10.000 lần, d_z với SD mẫu và Holm cho ba phép so trong mỗi dataset. Công thức cơ bản phù hợp với thiết kế ghép cặp nếu đơn vị độc lập và checkpoint đúng. CI là CI bootstrap riêng lẻ.

### Đối chiếu Bảng 5

Các giá trị lưu dưới đây chỉ dùng để xác định đầu ra notebook. Kiểm tra toán học độc lập từ d_z in trong bài vẫn nằm ở bảng phía trên. Chưa xác minh vector gốc.

| Dataset | Dòng | d_z in | p in | n lưu | d_z lưu | p t thô lưu | p Holm lưu |
|---|---:|---:|---:|---:|---:|---:|---:|
| ACDC | 1634 | 0.54 | 0.0028 | 40 | 0.5435 | 0.001410009 | 0.002820017 |
| ACDC | 1643 | 0.33 | 0.044 | 40 | 0.3286 | 0.04432940 | 0.04432940 |
| ACDC | 1652 | 0.79 | 3.8e-5 | 40 | 0.7900 | 1.266523e-5 | 3.799568e-5 |
| Synapse | 1677 | 0.97 | 0.0065 | 12 | 0.9661 | 0.006514333 | 0.006514333 |
| Synapse | 1686 | 1.44 | 0.0008 | 12 | 1.4350 | 0.0004213633 | 0.0008427267 |
| Synapse | 1695 | 1.66 | 0.0004 | 12 | 1.6653 | 0.0001248820 | 0.0003746459 |

Các p in ở Bảng 5 gần p Holm lưu theo độ làm tròn. Các p t thô cũng phù hợp xấp xỉ với d_z và n lưu theo hệ thức t = d_z√n. Điều này kiểm tra tính nhất quán số học, chưa xác nhận dữ liệu hoặc tính độc lập.

### Hai điểm cần xác minh

- ACDC dùng 40 volume từ test.list. Cần ánh xạ về ID bệnh nhân và ED/ES. Nếu có 20 người, tính lại d_z, CI, t và Holm từ 20 hiệu theo người. Các p lưu ở trên không phải p đã hiệu chỉnh cho sự phụ thuộc ED/ES.
- Cell cuối đặt tên model3 là `baseline+AUPM+SPCL` và model4 là `Full`. Bản thảo ghi hàng thứ ba của thiết kế là `Baseline+SPCL`, còn Full gồm cả hai. Đường dẫn model3 có chữ `Contras`, model4 có chữ `CP_MT`. Tên đường dẫn chưa đủ xác nhận cấu hình. Cần đối chiếu log và cấu hình huấn luyện của hai checkpoint trước khi gán hàng 1643/1686 và 1652/1695.

Nếu ba biến thể thực tế đúng như bảng, sửa nhãn mô tả trong báo cáo khi có bằng chứng. Nếu checkpoint không đúng cấu hình, cần tính lại với checkpoint đúng. Code hiện ghép bằng thứ tự volume đã sắp xếp và lọc cặp không hữu hạn, chưa kiểm tra ID bệnh nhân hay seed.

## Việc cần xác minh

1. ACDC xác nhận ID bệnh nhân và pha ED/ES, tính lại trên đơn vị độc lập đã định trước. Đối chiếu n = 20 với n = 40 chỉ giúp nhận diện khả năng sai đơn vị.
2. Synapse 50%, dòng 1141 có d_z = 0,62. Với n = 12, p t thô khoảng 0,05486 nên p Holm 1,5e-5 không phù hợp với giả định này. Chưa xác định d_z hay p là số sai.
3. Xuất vector điểm theo ID, pha, lớp, seed, subset và checkpoint. Từ cùng vector hiệu tính ΔDice, d_z, p thô, p Holm và CI. Ghi rõ đơn vị Dice và nhóm Holm.
4. Bảng 5 cần vector baseline và từng biến thể. Hai notebook bổ sung thực hiện Holm trên ba phép so. Cần xác minh nhãn checkpoint và đơn vị độc lập.
5. Khi có nhiều seed, giữ thông tin seed và báo biến thiên giữa lần chạy. Không nhân số bệnh nhân với số seed để tăng n.

## Giới hạn

Đây là kiểm tra tính nhất quán toán học từ số đã làm tròn. Chưa có vector điểm gốc để kiểm tra ghép cặp, CI, phân phối hiệu hoặc tái lập các kết quả. Không thể suy ra duy nhất số đúng từ bảng đã in. Notebook và bản thảo được giữ nguyên.
