# Lượt đối chiếu theo logic GitHub (version 4)

**Trạng thái:** Kaggle đang chạy 200 epoch trên version 4 của cùng kernel.

- Checkpoint selection được đổi để gọi `validation_cases()` nhưng hàm này trả `test_ids`, đúng như bản GitHub hiện tại.
- Aggregation trong validation/model selection được đổi sang `global_concat`, theo `configs/acdc_10.yaml` của GitHub.
- Đây là protocol có test leakage: test Dice được theo dõi mỗi epoch và dùng để chọn checkpoint. Kết quả version 4 chỉ nhằm đối chiếu hành vi code GitHub, không phải đánh giá độc lập.
- Kernel: https://www.kaggle.com/code/bkhuy2k4/pumix-acdc-10-percent-200-epochs (version 4).
- Khi version 4 hoàn tất, metrics mới sẽ được ghi ở phần cập nhật tiếp theo; kết quả của version trước ở dưới đây vẫn giữ nguyên.

---
# Báo cáo chạy PuMix trên ACDC

**Trạng thái:** Hoàn tất 200/200 epoch trên Kaggle GPU Tesla T4. Output và checkpoint đã tải về máy.

## Cấu hình lượt chạy

- Dataset: [`bkhuy2k4/acdc-new-dataset`](https://www.kaggle.com/datasets/bkhuy2k4/acdc-new-dataset)
- Notebook: [`pumix-acdc-10-percent-200-epochs`](https://www.kaggle.com/code/bkhuy2k4/pumix-acdc-10-percent-200-epochs)
- Nhãn: 7/70 bệnh nhân train (10%); các bệnh nhân còn lại trong train dùng làm unlabeled.
- Split: 70 bệnh nhân train, 10 validation, 20 test. Danh sách đã chuẩn bị có 1,282 train slices, 20 validation volumes và 40 test volumes.
- Best checkpoint: teacher tại **epoch 100**, validation Dice **90.685%**.
- Thời gian theo timestamp log: khoảng **8 giờ 28 phút**.
- Lượt này dùng script self-contained đã chỉnh để đọc volume HDF5 từ dataset Kaggle; đây không phải chạy trực tiếp file notebook gốc `code_pumix.ipynb`.

## Kết quả test

Các số dưới đây dùng `per_volume_mean`, tức tính metric từng volume rồi lấy trung bình đều giữa các volume. Dice/Jaccard/ASD/HD95 lần lượt:

| Cấu trúc | Dice (%) | Jaccard (%) | ASD | HD95 |
| --- | ---: | ---: | ---: | ---: |
| RV | 83.04 | 72.09 | 0.55 | 2.67 |
| Myo | 80.62 | 68.10 | 2.00 | 7.44 |
| LV | 83.98 | 74.88 | 4.44 | 13.01 |
| **Trung bình** | **82.55** | **71.69** | **2.33** | **7.70** |

Nếu gộp voxel của tất cả volume trước khi tính overlap, Dice là **84.97%** và Jaccard **73.94%**. Đây là cách aggregation khác, nên không dùng số này làm so sánh chính với kết quả trung bình theo volume. Surface metrics trong `global_concat` cũng không nên dùng làm đại diện: nối volume theo trục z có thể tạo bề mặt giả giữa các volume.

## So với số liệu trong paper

Bảng ACDC 10% trong paper ghi PUMix ở **300 epoch**: Dice **91.08%**, Jaccard **83.75%**, ASD **0.40**, 95HD **1.00**. So với đó, kết quả per-volume ở lượt 200 epoch thấp hơn **8.53 điểm phần trăm Dice** và **12.06 điểm phần trăm Jaccard**. ASD và HD95 cao hơn lần lượt khoảng **1.93** và **6.70** đơn vị.

Đây chưa phải tái lập cùng cấu hình vì số epoch khác nhau. Ngoài ra, evaluator hiện gọi ASD/HD95 với spacing mặc định `(1,1,1)`, nên khoảng cách của lượt này ở voxel units; chỉ nên so sánh trực tiếp với paper nếu paper dùng cùng quy ước spacing.

## Nhận xét về độ khớp code

Kaggle log xác nhận training hoàn tất đủ 200 epoch, best checkpoint được chọn theo teacher validation Dice và test được chạy trên 40 volume. Tuy nhiên, Dice test **82.55%** thấp hơn đáng kể so với paper dù validation đạt **90.69%**. Vì vậy lượt này xác nhận pipeline chạy end-to-end, nhưng **chưa đủ để kết luận implementation tái lập đúng kết quả paper**.

### Khác biệt model selection giữa GitHub và Kaggle

Đã xác nhận một lỗi quan trọng trong bản GitHub hiện tại: `code_github/code/dataloaders/acdc.py` định nghĩa `validation_cases()` nhưng trả về `test_ids`. Vòng train gọi hàm này mỗi epoch để tính teacher Dice và lưu checkpoint có Dice cao nhất. Vì vậy bản GitHub chọn checkpoint dựa trên **test set**, gây rò rỉ test vào model selection và có thể làm kết quả test báo cáo cao hơn.

Trong lượt Kaggle, `validation_cases()` đã được sửa để trả về `val_ids`; checkpoint được chọn trên validation riêng, còn test chỉ được dùng sau khi training kết thúc. Do đó hai kết quả không cùng protocol. Khác biệt này có thể giải thích một phần khoảng cách với con số paper, nhưng chưa chứng minh là nguyên nhân duy nhất.

Các điểm cần rà tiếp trước khi kết luận code đúng/sai:

1. Xác nhận paper/bảng kết quả có được tạo bằng code GitHub bị rò rỉ test hay bằng validation split đúng.
2. Labeled subset hiện lấy 7 bệnh nhân đầu trong train list; cần xác nhận đây có đúng subset paper dùng không.
3. Đối chiếu protocol aggregation và cách resize/evaluate giữa code hiện tại với code tạo bảng paper.
4. Nếu cần so sánh đầy đủ, chạy đúng 300 epoch theo cùng seed/split/subset và protocol validation.
5. Xác nhận đơn vị ASD/HD95 của paper và spacing truyền vào evaluator.

## Output đã lưu

- `kaggle_pumix/kaggle_output/outputs/pumix_acdc_10pct_200ep/metrics.json`
- `kaggle_pumix/kaggle_output/outputs/pumix_acdc_10pct_200ep/history.csv`
- `kaggle_pumix/kaggle_output/outputs/pumix_acdc_10pct_200ep/best.pth`
- `kaggle_pumix/kaggle_output/pumix-acdc-10-percent-200-epochs.log`

