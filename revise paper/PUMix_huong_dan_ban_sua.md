# PUMix — Hướng dẫn bản sửa

## Tệp sử dụng

- code_pumix_kaggle_revised.ipynb: notebook huấn luyện độc lập trên Kaggle.
- experiments/PUMix_evaluation_revised.ipynb: đánh giá theo ca, thống kê ghép cặp, biểu đồ và chẩn đoán ngoại tuyến.
- pumix_backbone.py, pumix_core.py, pumix_stats.py, pumix_eval.py: mã nguồn tương ứng để chỉnh sửa và tái tạo notebook.
- build_revised.py: tạo lại hai notebook từ mã nguồn và notebook gốc. Chạy từ thư mục này bằng Python khi chỉnh các tệp nguồn.

Notebook gốc và các notebook thí nghiệm cũ được giữ nguyên.

## Chạy

1. Mở notebook huấn luyện trên Kaggle. Sửa CONFIG.root thành đường dẫn thực tế chứa dữ liệu. Chọn dataset, uratio, split_seed, seed, epochs và RUNS.
2. Chạy RUN_SMOKE trước để kiểm tra forward, backward và trao đổi patch trên môi trường Kaggle. Sau đó bật RUN_TRAIN khi muốn huấn luyện.
3. Kết quả lưu theo dataset, tỷ lệ nhãn, tên cấu hình, seed chia tập và seed huấn luyện. Mỗi lần chạy cùng đường dẫn sẽ ghi đè last.pt và history.json. Sao lưu trước khi chạy lại nếu cần.
4. Mở notebook đánh giá sau khi chốt cấu hình. Chỉnh EVAL và bật RUN_EVAL. Dùng tên method giống nhau trong toàn bộ quy trình. Đưa các CSV cùng một seed và cùng tập ca vào CSV_PATHS để tính thống kê. Chạy riêng cho mỗi seed hoặc subset.
5. Với chẩn đoán nhãn giả, cung cấp manifest JSON dạng danh sách gồm phase và path của các ca train đã giấu GT. Dùng checkpoint ở các epoch cố định trong DIAGNOSTICS. File h5 hoặc npz cần có image và label. GT ẩn chỉ được dùng sau huấn luyện. Không dùng kết quả này để chọn checkpoint.

## Cấu hình

Các tên MT, MT_AUPM, MT_MSPR_SPCL và Full tạo bảng tổng thể. AUPM_random, AUPM_L_to_U, AUPM_U_to_L và AUPM_center bổ sung đối chứng cho phép trao đổi. Để khảo sát riêng AUPM, các cấu hình này tắt contrastive. Có thể chạy thêm Full với mix được thay bằng random nếu cần kiểm tra tương tác khi SPCL bật.

MSPR_D3_noEMA, MSPR_D3_EMA, MSPR_multi_noEMA và Full tạo thiết kế hai yếu tố. SPCL_off, SPCL_confidence, SPCL_anchor, Full và SPCL_nearest khảo sát chọn mẫu. SPCL_nearest thay điều kiện anchor bằng prototype gần nhất trùng nhãn. Các cấu hình có thể trùng nhau về chức năng và được dùng lại nếu mọi tham số trùng khớp.

## Quyết định triển khai

- Giữ U-Net và ba mức feature từ notebook Kaggle. Các nhánh được viết lại để có cùng lịch học cố định, khởi tạo, số bước và cách tính loss. Bản này là triển khai sửa đổi cần chạy lại, chưa xác nhận tương đương số học với checkpoint cũ.
- Không dùng test để điều khiển LR hoặc chọn checkpoint. Dùng teacher tại epoch cuối. Lịch cosine cố định thay cho ReduceLROnPlateau của bản gốc.
- Chia bệnh nhân bằng seed trên danh sách ID đã sắp xếp. ACDC lấy phần nguyên của tỷ lệ, tối thiểu một ca. Synapse làm tròn gần nhất. Kiểm tra split.json và số ca thực tế trước khi báo cáo. Các ID được nhận diện bằng phần trước dấu gạch dưới.
- Weak và strong dùng cùng phép xoay/lật; strong thêm nhiễu cường độ. Patch cố định 25% theo mặc định, thay cho tỷ lệ ngẫu nhiên 20–30% của bản gốc. Các chiều trao đổi dùng chung mask. Khi chỉ bật một chiều, số pixel theo nguồn thay đổi, được ghi trong source_pixels.
- MT vẫn giám sát U. Mỗi cấu hình dùng loss CE và Dice riêng cho pixel GT và pseudo trong cặp ảnh, cộng loss supervised trên ảnh labeled strong. Pseudo confidence dùng để chọn anchor. Các trọng số loss được cố định trong code và config.
- Projector được đưa vào optimizer. Prototype được cập nhật từ feature labeled của Student và pixel Teacher có confidence cao. Theo dõi riêng lớp đã khởi tạo. Giới hạn 512 anchor và 512 ứng viên negative để kiểm soát bộ nhớ. N_B dùng điều kiện prototype gần nhất trùng pseudo-label, khác lớp anchor và ứng viên không đạt tiêu chí anchor. Việc lấy mẫu hữu hạn làm thay đổi tập negative so với công thức đầy đủ.
- history.json ghi thời gian train mỗi bước tính theo thời gian cả epoch, gồm tải dữ liệu và đồng bộ GPU, cùng bộ nhớ CUDA cấp phát đỉnh. Thời gian lưu checkpoint không nằm trong phép đo. Độ trôi prototype tính trên prototype raw giữa cuối hai epoch liên tiếp. Margin là cosine của lớp gán trừ cosine đối thủ gần nhất trên các lớp có prototype.
- class_eligible và class_agree đếm trước giới hạn lấy mẫu. Tỷ lệ giữ theo lớp = class_eligible / class_pixels. Khi báo cáo cần phân biệt đồng thuận prototype với độ đúng theo GT thật.

## Đánh giá

CSV có một hàng cho mỗi lớp foreground và phase/volume. Điểm bệnh nhân trong thống kê là trung bình các hàng hợp lệ của bệnh nhân. Kiểm định hoán vị dấu hai phía dùng hiệu ghép cặp theo bệnh nhân, bootstrap theo bệnh nhân và Holm trong nhóm so sánh. interaction_test tính Full − MT_AUPM − MT_MSPR_SPCL + MT. Cần kiểm tra đủ ca và lớp giữa các phương pháp trước khi diễn giải.

ASD và HD95 dùng khoảng cách bề mặt hai chiều gộp. Khi thiếu spacing, đơn vị là voxel trên lưới gốc. Có thể cung cấp spacing đã xác minh theo thứ tự Z,H,W trong từng mục manifest khi gọi evaluate trực tiếp. Nếu cả hai mask rỗng, Dice là NaN. Nếu chỉ một mask rỗng, Dice bằng 0 và khoảng cách bề mặt là NaN, có cờ one_empty. Báo cáo số ca rỗng và quy tắc này khi tổng hợp.

Synapse dùng val.txt theo bố cục notebook gốc. Cần xác nhận đây có phải tập test độc lập trong nghiên cứu hay không. ACDC dùng test.list. Đối chiếu ID phase với bệnh nhân thực tế trước khi dùng thống kê ghép cặp.

## Trạng thái xác minh

Đã kiểm tra cú pháp Python và cấu trúc JSON của notebook. Môi trường soạn bản sửa thiếu PyTorch, NumPy, SciPy, OpenCV và h5py nên chưa chạy được kiểm thử tensor hay huấn luyện trên dữ liệu thật. Chưa có kết quả thực nghiệm mới hoặc xác nhận rằng các số trong bản thảo đã được tái lập.
