# PUMix | Kế hoạch sửa bài để nộp tạp chí Q1

**Đề xuất ngày 22/12/2026.** Giữ kiến trúc và bốn nhóm ablation của kế hoạch ngắn. Hoàn thành mục 1 trước khi chạy hàng loạt. Tập trung bài vào cách phân bổ vùng bất định và cách lựa chọn mẫu cho contrastive learning. Có thể giữ hai bộ dữ liệu nếu giới hạn kết luận trong các điều kiện đã đánh giá.

## 1. Việc làm trước khi dùng GPU

| Ưu tiên | Điểm cần xử lý | Điều kiện hoàn thành |
|---|---|---|
| 1 · Synapse | R3.2, R2.6. Bảng 2 và 5 cùng ghi 57,54. Bảng 7 ghi 61,47 ± 6,00. Chênh 3,93 điểm hoàn toàn có thể xảy ra giữa một lần chạy và trung bình nhiều tập nhãn. | Liệt kê từng subset, điểm, seed, test ID, preprocessing, checkpoint và phiên bản metric. Đánh dấu subset của Bảng 2 có thuộc nhóm Bảng 7 hay không. Reviewer nhắc 5 subset nhưng bản TeX chỉ ghi “multiple”. Xác nhận số thật, khai báo SD mẫu hay tổng thể. Không suy đoán hoặc chọn lại subset theo điểm. |
| 2 · Lịch học và checkpoint | R2, AE. Dòng 737–745 ghi Synapse 60/40 và giảm LR theo validation Dice. Không có mô tả nguồn validation của Synapse. | Khôi phục lịch LR, tín hiệu scheduler, tiêu chí chọn Student/Teacher và checkpoint cho từng baseline. ACDC có thể dùng 70/10/20 với validation. Synapse 18/12 có thể dùng lịch LR cố định và epoch cuối đã chốt trước. Nếu cần tuning thì dùng nội bộ phần train, ghi rõ ngân sách nhãn. |
| 3 · Đơn vị phân tích | Dòng 744 ghi per-volume, dòng 1198 ghi patient-level. Các p-value cần đối chiếu, đặc biệt ACDC và Synapse 50%. | Xuất điểm từng bệnh nhân, pha và lớp. Kiểm tra ED/ES của cùng người. Tính lại thống kê ghép cặp từ cùng vector hiệu. Xem bảng kiểm 38 phép so sánh đi kèm. |
| 4 · Không gian ảnh | R3.3. Dòng 350–400, 687–704 chưa thể hiện cách đưa entropy và confidence sang ảnh strong và hai ảnh mix. | Dùng chung biến đổi hình học cho hai view của cùng ảnh hoặc ánh xạ đúng tọa độ. Thử với ảnh đánh dấu tọa độ qua xoay, lật và resize. Lưu overlay. Kiểm tra nhãn rời rạc, vùng ngoài ảnh, confidence ở vùng GT và lưới D3. |
| 5 · SPCL và MSPR | R3.1, R3.4 và phụ lục A. Điều kiện c_min khác nhãn chỉ loại lớp xa nhất. Eq. 20 thiếu ràng buộc non-anchor dù lời văn có nêu. | So khớp Eq. 17–23 với code. Kiểm tra giao hai tập negative, phép hợp hay nối có trùng, nhiệt độ áp dụng một lần, tập rỗng, lớp chưa có prototype, detach và khởi tạo. Nếu giữ Eq. 20 như cũ, mô tả đúng phần giao. |

**Quy tắc dùng lại kết quả.** Chỉ sai nhãn bảng hoặc script thống kê thì tính lại từ đầu ra hợp lệ. Nếu toàn bộ quá trình huấn luyện độc lập với test và còn checkpoint đúng quy tắc đã định, có thể đánh giá lại checkpoint đó. Nếu test đã điều khiển LR, tuning hoặc nếu sửa thuật toán làm thay đổi gradient, chạy lại các cấu hình chịu ảnh hưởng. Nếu test cũ từng góp phần chọn thiết kế, công bố hạn chế này và ưu tiên tập xác nhận độc lập khi có thể. Chạy lại trên cùng test không xóa lịch sử sử dụng test.

**Bộ hồ sơ tái lập.** Mỗi dòng kết quả cần truy được về commit, môi trường, cấu hình, ID train/val/test, ID có nhãn, seed huấn luyện, số bước, lịch LR, checkpoint, mạng dùng suy luận và script đánh giá. Chia trước khi cắt lát. Ghi rõ 3/70 ≈ 4,29% và 2/18 ≈ 11,11% nếu vẫn dùng tên quy ước 5% và 10%. Trình bày cách ghép lát thành volume, voxel spacing, đơn vị ASD/HD95, cách xử lý mask rỗng. Kiểm tra lại quyền truy cập repo và chạy thử từ môi trường sạch.

## 2. Thí nghiệm nên làm

**Điểm quyết định về AUPM.** Theo hai công thức trộn, mỗi pixel từ ảnh U xuất hiện đúng một lần trong cặp ảnh đầu ra khi dùng cùng mask nhị phân M. Phần (1−M) nằm ở ảnh U đã trộn, phần M sang ảnh L đã trộn. Nếu giữ nguyên nhãn giả và đếm mọi pixel U đúng một lần, tổng số nhãn giả sai vẫn như cũ. Ngữ cảnh và gradient có thể thay đổi. Chỉ đo tỷ lệ lỗi giảm trên nhánh L→U sau khi thay vùng khó bằng GT sẽ đánh giá sai cơ chế.

| Nhóm | Thiết kế đề xuất | Bằng chứng cần báo cáo |
|---|---|---|
| Tổng thể | MT, MT+AUPM, MT+MSPR+SPCL, Full. Xác nhận cấu hình của dòng +SPCL cũ và ghi đầu vào thay thế cho SPCL khi không có ảnh trộn. | Dice, HD95 và chênh lệch Full với từng nhánh, trên cả hai dataset. Ghi rõ loss nhất quán của MT khi tắt AUPM để tránh vô tình bỏ luôn giám sát U. |
| AUPM | Không trộn, random hai chiều cùng số patch, chỉ L→U, chỉ U→L, hai chiều cùng mask entropy. Giữ số bước, số ảnh đi qua Student và cách chuẩn hóa loss tương đương. | So entropy với random để tách hiệu quả chọn vùng. Kiểm tra tỷ lệ pixel GT và pseudo-label ở từng nhánh, tránh so sánh khác hẳn lượng giám sát. |
| MSPR | D3 hoặc D1+D2+D3 × tắt/bật EMA prototype. Giữ Teacher EMA. Khi đổi số kênh đầu vào, giữ chiều embedding đầu ra và báo thay đổi số tham số projector. | Dice, HD95, độ trôi trung bình 1−cos(p_t,p_t−1) theo lớp ở các lần cập nhật hợp lệ. EMA tự làm mượt nên cần thêm chất lượng phân lớp bằng prototype hoặc Dice. |
| SPCL | Cố định AUPM và MSPR. So không CL, prototype contrastive chỉ lọc confidence với negative khác lớp, thêm lọc anchor Eq. 17, thêm N_B đầy đủ. So thêm c_max = nhãn thay riêng Eq. 17. | Cố định ngân sách lấy mẫu và nhiệt độ. Báo tỷ lệ anchor được giữ theo lớp, độ đúng, tỷ lệ khớp prototype gần nhất, tỷ lệ negative sai nếu có GT ẩn, Dice và khoảng cách cosine giữa lớp đúng với lớp cạnh tranh gần nhất. |

**Phép đo đáp ứng R2.3.** Chọn ca trong phần train được coi như không nhãn. Giấu GT hoàn toàn khỏi training, chọn checkpoint và tuning. Đánh giá ngoại tuyến theo các mốc epoch cố định.

1. Đo lỗi nhãn giả của Teacher trước trộn trên toàn ảnh, trong M và ngoài M. Sau trộn, truy nguồn từng pixel về đúng ảnh và đúng GT đã biến đổi. Báo riêng hai nhánh, tỷ lệ pixel U còn lại và lỗi gộp trên các pixel U. Phân biệt lỗi của nhãn mục tiêu với lỗi của dự đoán Student.
2. So MT, BCP, random và AUPM trên cùng ảnh gốc không trộn. Theo dõi lỗi Teacher và xác suất một pixel sai vẫn sai ở mốc sau, trên cùng tọa độ, cùng lớp và cùng tiêu chí. Báo foreground theo lớp để nền không chi phối. Chỉ kết luận về sự tích lũy lỗi nếu có bằng chứng theo thời gian.
3. Nếu chỉ có Dice cuối tốt hơn, viết rằng phép trao đổi thay đổi ngữ cảnh của vùng bất định và cải thiện Dice trong cấu hình đã thử. Bỏ kết luận rằng AUPM đã ngăn confirmation bias.

**Thứ tự tiết kiệm tài nguyên.** Thử nghiệm kỹ thuật trên ACDC 7/70, dùng validation để kiểm tra pipeline. Tái sử dụng cấu hình trùng nhau giữa các bảng khi mọi yếu tố khớp. Chốt kế hoạch trước khi xem test. Ưu tiên 3 seed cố định cùng tập nhãn cho MT, BCP, PUMix và ít nhất một đối chứng gần đây nếu đủ tài nguyên. Xác nhận đối chứng quyết định trên Synapse 2/18. Phân tích thay đổi tập nhãn riêng, cố định seed hoặc lặp cùng bộ seed trên mỗi subset. Nếu nguồn lực hạn chế, giảm số đối chứng cũ trước khi bỏ random hoặc standard prototype contrastive. Dataset thứ ba, backbone khác và thêm t-SNE có thể để sau.

## 3. Sửa bài theo từng phần

- **Abstract và Introduction, dòng 158–232.** Giữ hai đóng góp chính gồm phân bổ vùng bất định bằng mask chung và dùng prototype đa tỉ lệ để lọc mẫu cho contrastive learning. Trình bày MSPR như cách xây dựng tham chiếu của SPCL. Tránh khẳng định SOTA, superior generalization hoặc loại bỏ confirmation bias khi chưa có phép đo tương ứng.
- **Related Work, dòng 255–266.** Bản hiện có đã nhắc BCP, CPL và PAMT. Mở rộng so sánh theo bảng dưới. Tránh tuyên bố lần đầu trộn hai chiều dựa trên bất định.
- **Method, dòng 453–493 và 687–714.** Ghi riêng momentum Teacher và prototype, cách gộp Student/Teacher theo số pixel hay theo nhánh. Dùng số lớp C riêng với số mẫu N. Thuật toán cần chuyển cả xác suất hoặc entropy và confidence vào các khối liên quan, vì argmax không đủ để tính entropy. Chỉ rõ cách xác định nhãn và confidence trên lưới đặc trưng. Dùng thuật ngữ cosine similarity cho InfoNCE.
- **Implementation, dòng 743.** Công thức ramp-up in trong bài giảm trở lại sau epoch 20 nếu dùng trực tiếp. Nếu code giữ nguyên sau warm-up, ghi min(t/T, 1) trong công thức. Ghi rõ dữ liệu dùng chọn K, k, τ và β.
- **Bảng 5, dòng 1708.** Theo số cũ, Full cao hơn nhánh đơn tốt nhất 0,84 điểm Dice trên ACDC và 1,06 điểm trên Synapse. Tương tác cộng tính Full − AUPM − SPCL + MT lần lượt là −0,41 và −2,14 điểm. Chưa có căn cứ cho “profound synergy”. Đây là mô tả các trung bình đã in, chưa kiểm định tương tác và không chứng minh tác động đối kháng.
- **Sensitivity, dòng 1800 và 1815.** Đoạn văn ghi 95HD = 0,40 trong khi Bảng 1, 5 và 6 ghi ASD = 0,40 và 95HD = 1,00. Đối chiếu file dữ liệu của hình, metric và đơn vị trước khi sửa.
- **Discussion, dòng 1824–1949.** Synapse có SD 6,00, cao hơn các đối chứng trong Bảng 7. Tránh suy ra ổn định nhất hoặc khẳng định subset có chất lượng tốt hơn. Định lượng ca bỏ sót, false positive trên lát vắng cơ quan và mức độ bằng thể tích FP hoặc recall từng cơ quan, nêu mẫu số. Bảng 3 cho thấy PUMix đạt 18,50 Dice ở tụy và 36,86 ở túi mật, cần thảo luận mức tuyệt đối ngay cả khi đứng đầu ở tụy. Rút phần domain adaptation về giới hạn chưa kiểm chứng.
- **Chi phí và bản nộp.** Theo Bảng 4, thời gian train mỗi iteration cao hơn BCP khoảng 41% và bộ nhớ đỉnh cao hơn khoảng 55%. Nêu điều kiện đo riêng cho train và inference. Bỏ tên tạp chí mẫu Nuclear Physics B ở dòng 53, bỏ đánh dấu màu, kiểm tra tài liệu tham khảo, hình, link code và yêu cầu ẩn danh của nơi nộp.

## 4. Định vị với nghiên cứu gần nhất

| Nguồn đã tra | Điểm cần phân biệt |
|---|---|
| [Bai và cộng sự, BCP, CVPR 2023](https://openaccess.thecvf.com/content/CVPR2023/papers/Bai_Bidirectional_Copy-Paste_for_Semi-Supervised_Medical_Image_Segmentation_CVPR_2023_paper.pdf) và [Chi và cộng sự, ABD, CVPR 2024](https://openaccess.thecvf.com/content/CVPR2024/papers/Chi_Adaptive_Bidirectional_Displacement_for_Semi-Supervised_Medical_Image_Segmentation_CVPR_2024_paper.pdf) | BCP đã trộn L/U hai chiều. ABD-R dùng confidence giữa các ảnh U đã tăng cường. So sánh nguồn patch, cách chọn và cặp ảnh nhận. |
| [Dong và cộng sự, FD-HCL, 2025, §3.3](https://doi.org/10.3390/fractalfract9120828) | UB-CP đã đưa vùng U có bất định cao sang L, chiều L→U dùng vùng trung tâm. PUMix mô tả một mask entropy chung. Đối chứng sát nhất là giữ U→L theo entropy, thay riêng L→U bằng mask trung tâm hoặc ngẫu nhiên cùng diện tích. Đây là biến thể kiểm soát, không ghi là tái lập toàn bộ FD-HCL. Nếu dùng hai mask khác nhau, báo lượng pixel U trùng và bị bỏ. |
| [Zhang và cộng sự, PAMT, Pattern Recognition 2025](https://doi.org/10.1016/j.patcog.2025.111722) và [Lv và cộng sự, CPL, Pattern Recognition 2026](https://doi.org/10.1016/j.patcog.2025.112321) | PAMT dùng tâm lớp con cùng PGPC và APC. CPL học prototype qua cluster queries và đối chiếu Teacher–Student. Làm rõ PUMix gộp đặc trưng decoder theo lớp, dùng prototype dương và pixel âm. |
| [Wang và cộng sự, CMPB 2026](https://doi.org/10.1016/j.cmpb.2025.109128) | MPUE dùng prototype hỗn hợp để ước lượng bất định. PUMix dùng entropy dự đoán để chọn patch và quan hệ với prototype để chọn mẫu contrastive. Ứng viên đối chứng gần có [mã tác giả dẫn](https://github.com/sjmei2004/Uncertainty-Aware-Collaborative-Learning-with-Mixed-Images). |

Đây là đối chiếu có mục tiêu. Với PAMT, CPL và Wang, các nhận xét dựa trên abstract và phần nội dung nhà xuất bản cho xem. Không so trực tiếp điểm lấy từ bài khác khi chưa khớp dữ liệu và protocol.

## 5. Chọn tạp chí và quyết định nộp

1. **Computerized Medical Imaging and Graphics** — ưu tiên nếu bài tập trung vào phân đoạn MRI/CT, độ chính xác biên và phân tích theo cơ quan. [SJR 2025, Q1](https://www.scimagojr.com/journalsearch.php?q=23607&tip=sid). Ví dụ cùng chủ đề là [Hu và cộng sự, 2026](https://doi.org/10.1016/j.compmedimag.2026.102813).
2. **Computer Methods and Programs in Biomedicine** — phù hợp khi mã nguồn, quy trình đánh giá và bằng chứng cho thuật toán đã hoàn chỉnh. [SJR 2025, Q1](https://www.scimagojr.com/journalsearch.php?clean=0&q=23604&tip=sid). Cần phân biệt kỹ với Wang và cộng sự ở trên.

Dùng Q1 theo SCImago SJR 2025 để sàng lọc. Nếu đơn vị yêu cầu JCR, đối chiếu đúng hạng mục và năm được công nhận trong Clarivate trước khi nộp.

**Có thể nộp khi** mỗi số đều truy được về dữ liệu gốc, quy tắc chọn mô hình độc lập với test, code và phương trình đồng nhất, điểm chính được so với đối chứng gần và mọi kết luận về cơ chế đều có phép đo tương ứng hoặc đã được thu hẹp. Nếu chưa truy được số cũ, thay bằng kết quả có thể tái lập và ghi rõ phạm vi dữ liệu thực sự đã đánh giá.
