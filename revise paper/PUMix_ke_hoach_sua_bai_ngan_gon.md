# PUMix – Kế hoạch sửa bài trước submission

**Mục tiêu:** sửa các điểm reviewer dễ chất vấn nhất, không thêm module mới. Ưu tiên: (1) protocol/checkpoint, (2) AUPM, (3) MSPR–SPCL, (4) manuscript.

## 1. Các bảng ablation cần có

### Table 1. Overall component ablation – sửa Table 5 hiện tại

Mục đích: thể hiện đóng góp ở cấp framework. Đổi tên `+SPCL` thành `+MSPR+SPCL` nếu cấu hình thực tế dùng cả hai module.

| Method | AUPM | MSPR | SPCL | ACDC Dice | Synapse Dice |
|---|:---:|:---:|:---:|---:|---:|
| Mean Teacher | – | – | – | 88.82* | 53.14* |
| MT + AUPM | ✓ | – | – | 90.24* | 56.34* |
| MT + MSPR + SPCL | – | ✓ | ✓ | 90.07* | 56.48* |
| **Full PUMix** | ✓ | ✓ | ✓ | **91.08*** | **57.54*** |

`*` Là số liệu trong Table 5 hiện tại; chỉ giữ sau khi xác nhận được tạo bằng protocol checkpoint selection hợp lệ. Bổ sung Jaccard và một metric biên nếu đã có kết quả.

### Table 2. AUPM ablation – cần bổ sung

Mục đích: chứng minh đóng góp riêng của hai hướng mixing.

| Variant | Labeled → Unlabeled (L→U) | Unlabeled → Labeled (U→L) | Dice | Jaccard | ASD / 95HD |
|---|:---:|:---:|---:|---:|---:|
| No mixing / baseline | – | – | — | — | — |
| L→U only | ✓ | – | — | — | — |
| U→L only | – | ✓ | — | — | — |
| **Full AUPM** | ✓ | ✓ | — | — | — |

**Thiết kế:** chỉ thay đổi hướng mixing; giữ nguyên split, labeled subset, training schedule, backbone và các module khác. Chạy trước ở một setting supervision thấp. Nếu baseline không có mixing, chỉ thêm random/standard PatchMix khi cần tách tác dụng mixing nói chung khỏi uncertainty-guided selection.

**Cần chứng minh:** L→U có cải thiện pseudo-supervision không; U→L có đóng góp bổ sung không; full AUPM có tốt hơn từng hướng riêng không. Không tuyên bố synergy nếu kết quả không thể hiện điều đó.

### Table 3. MSPR ablation – tách ảnh hưởng của multi-scale và prototype EMA

Mục đích: kiểm tra độc lập hai yếu tố của MSPR: (1) sử dụng feature ở nhiều decoder levels và (2) cập nhật prototype bằng EMA để ổn định theo thời gian. So sánh được thực hiện trong cùng SPCL; không tạo cấu hình “MSPR-only” nếu MSPR không có loss segmentation độc lập.

| Prototype configuration | Feature levels | Prototype EMA | Dice | 95HD |
|---|---|:---:|---:|---:|
| Single-scale | D3 | No | — | — |
| Single-scale | D3 | Yes | 90.18* | 1.33* |
| Multi-scale | D1 + D2 + D3 | No | — | — |
| **Multi-scale (MSPR)** | **D1 + D2 + D3** | **Yes** | **91.08*** | **1.00*** |
| Two-scale | D2 + D3 | Yes | 90.21* | 1.41* |
| Two-scale | D1 + D3 | Yes | 90.58* | 1.28* |

`*` Là số liệu Table 6 hiện tại và chỉ được gán cho cột `Prototype EMA = Yes` nếu kiểm tra code/log xác nhận các thí nghiệm đó có bật prototype EMA. Hai hàng `Prototype EMA = No` là các lần chạy bổ sung cần thực hiện. Nếu Table 6 hiện tại không bật EMA, không được chuyển số liệu cũ sang hàng `Yes`; hãy xác định đúng cấu hình từ code/log và cập nhật bảng tương ứng.

**Thiết kế để tách hai yếu tố:** giữ nguyên Student/Teacher, Teacher EMA momentum, projector, loss, confidence threshold, sampling, training schedule và split. Chỉ thay đổi feature levels hoặc prototype EMA. Khi tắt prototype EMA, dùng prototype tính từ batch hiện tại trực tiếp; khi bật, cập nhật theo \(p_c^{(t)}=m p_c^{(t-1)}+(1-m)\mu_c^{(t)}\), sau đó áp dụng cùng bước normalization. Cần ghi rõ \(m\) trong Implementation Details. Việc tắt prototype EMA không được đồng nghĩa với việc tắt EMA của Teacher network.

**Hai so sánh chính cần rút ra:** (a) D3 + EMA so với D3 không EMA để đánh giá temporal prototype update; (b) D1+D2+D3 + EMA so với D1+D2+D3 không EMA để đánh giá EMA trong cấu hình multi-scale. So sánh D3 + EMA với D1+D2+D3 + EMA đánh giá lợi ích multi-scale khi có temporal update. Giữ các hàng D2+D3 và D1+D3 nếu muốn tận dụng kết quả Table 6 hiện tại; không cần chạy lại chúng nếu protocol và EMA setting đã đúng.

### Table 4. SPCL ablation – cần bổ sung

Mục đích: tách tác dụng của contrastive learning thông thường khỏi prototype-geometry-based selection/mining.

| Variant | Prototype positive | Geometry-aware anchor screening | Geometry-aware negative mining | Dice | 95HD |
|---|:---:|:---:|:---:|---:|---:|
| No contrastive loss | – | – | – | — | — |
| Standard prototype contrastive | ✓ | – | – | — | — |
| SPCL without geometry-based negative mining | ✓ | ✓ | – | — | — |
| **Full SPCL** | ✓ | ✓ | ✓ | — | — |

Giữ MSPR, projector, loss weight và training schedule cố định. Nếu không thể tắt riêng anchor screening và negative mining một cách công bằng, chỉ giữ hai cấu hình: Standard prototype contrastive và Full SPCL.

**Audit trước khi chạy:** đối chiếu Equation (17), (20) với code; thống kê anchor/negative theo class; kiểm tra false negative. Chỉ báo cáo false-negative rate nếu có ground truth phù hợp để phân tích offline, không dùng nhãn đó trong training.

### Bảng kết quả chính – độ ổn định

| Method | Patient split | Labeled subset | Training seeds | Dice (Mean ± Std) |
|---|---|---|---|---:|
| Baseline | Fixed | Fixed | 0, 1, 2 | — |
| PUMix | Same fixed split | Same fixed subset | 0, 1, 2 | — |

Giữ patient split và labeled/unlabeled subset cố định giữa training seeds. Nếu thay đổi labeled subset, phải gọi đó là repeated labeled splits và báo cáo riêng; không gộp hai nguồn biến thiên mà không giải thích.

---

## 2. Protocol cần chốt trước khi chạy lại

| Dataset | Train | Validation | Test | Checkpoint selection |
|---|---:|---:|---:|---|
| ACDC | 70 | 10 | 20 | Best validation Dice |
| Synapse | 18 | Không tách riêng | 12 | Fixed schedule / checkpoint xác định trước |

**Quy tắc:** không chọn checkpoint theo test Dice. Synapse có thể giữ split 18/12 không validation nếu training duration và checkpoint rule được xác định trước, độc lập với test. Nếu kết quả cũ từng chọn theo best test Dice, phải chạy lại theo rule mới; không tuyên bố test cũ hoàn toàn untouched nếu nó đã ảnh hưởng đến quyết định phát triển mô hình.

Tách hai seed trong code:

```python
DATA_SPLIT_SEED = 42  # Chọn labeled/unlabeled patients
TRAIN_SEED = 0        # Initialization, shuffle, augmentation, sampling
```

Đối với main comparison, nên chạy 3 training seeds trên cùng split và cùng labeled subset nếu tài nguyên cho phép. Lưu patient IDs, configs, checkpoint rule, predictions và per-volume metrics.

---

## 3. Các phần manuscript cần sửa hoặc bổ sung

Các đoạn tiếng Anh dưới đây là **text mẫu**. Chỉ sử dụng sau khi kiểm tra code và thay placeholder bằng thông tin thực tế.

### 3.1. Abstract – viết lại câu mô tả phương pháp

> We propose PUMix, a semi-supervised medical image segmentation framework that addresses uncertainty propagation at the data level and unreliable feature discrimination at the representation level. PUMix introduces Asymmetric Uncertainty-Guided PatchMix (AUPM) to perform complementary labeled-to-unlabeled rectification and unlabeled-to-labeled hardening. It further combines Multi-Scale Prototype Representation (MSPR) with Structure-aware Prototype Contrastive Learning (SPCL) to construct stable class representations and guide feature discrimination. Experiments on ACDC and Synapse demonstrate the effectiveness of the proposed framework under limited annotation settings, achieving [ACDC result] and [Synapse result].

Không dùng “state-of-the-art” hoặc “significantly outperforms” nếu kết quả cuối cùng chưa hỗ trợ trực tiếp.

### 3.2. Introduction – thay/viết lại research gap

> Existing semi-supervised segmentation methods mainly improve learning through consistency regularization, pseudo-labeling, or data mixing. However, uncertainty is not always explicitly used to assign different roles to labeled and unlabeled regions during mixing. Meanwhile, contrastive learning based on noisy pseudo-labels may construct unreliable positive and negative pairs. Prototype-based learning provides class-level references, but prototypes extracted from a single feature level may not preserve both semantic information and spatial details. These observations motivate PUMix, which jointly improves data-level supervision through asymmetric uncertainty-guided mixing and feature-level discrimination through multi-scale, prototype-guided contrastive learning.

Sau đoạn này, nêu ba câu hỏi thực nghiệm: hai hướng AUPM có đóng góp riêng không; multi-scale prototype có lợi hơn single-scale không; prototype geometry có cải thiện contrastive learning không.

### 3.3. Related Work – bổ sung so sánh với BCP, CPL và PAMT

> Unlike conventional bidirectional copy-paste methods such as BCP, AUPM uses predictive uncertainty to identify regions and assigns different learning roles to the two mixing directions. In contrast to prototype-based approaches such as CPL and PAMT, PUMix constructs prototypes from hierarchical decoder representations and uses prototype-to-embedding relations to guide anchor selection and negative mining. The distinction of PUMix therefore lies not merely in introducing prototypes, but in combining multi-scale prototype construction with geometry-aware contrastive supervision.

Kiểm tra cơ chế chính xác trong paper gốc của CPL/PAMT trước khi giữ đoạn này. Không tuyên bố PUMix vượt trội về thực nghiệm nếu chưa có reproduction trực tiếp và công bằng.

### 3.4. Experimental Setup – thay đoạn mô tả split/checkpoint

> For ACDC, the dataset was divided at the patient level into 70 training, 10 validation, and 20 test cases. The validation set was used for learning-rate scheduling and checkpoint selection, while the test set was reserved for final evaluation. For Synapse, we used 18 training volumes and 12 test volumes. No separate validation subset was used for this protocol; therefore, the training duration and checkpoint selection rule were fixed before test evaluation. The test set was not used for checkpoint selection or hyperparameter tuning.

Chỉ dùng đoạn Synapse này nếu thực tế bạn chạy fixed schedule/checkpoint rule và không dùng test để lựa chọn.

### 3.5. Implementation Details – bổ sung seeds

> To assess training variability, we repeated the main experiments using [N] independent training seeds while keeping the patient-level data partition and labeled/unlabeled subset fixed. The training seed controlled model initialization, data shuffling, and stochastic augmentations. The labeled/unlabeled partitions were stored separately and were not regenerated when the training seed changed. We report the mean and standard deviation across independent runs.

Nếu thay đổi cả labeled subset giữa các lần chạy, phải mô tả riêng số labeled splits và không dùng đoạn này nguyên trạng.

### 3.6. AUPM – bổ sung vai trò của hai hướng

> AUPM is designed to use uncertain regions differently in the two mixing directions. In the labeled-to-unlabeled direction, uncertain unlabeled regions are replaced with labeled patches and their ground-truth annotations, providing more reliable supervision. In the unlabeled-to-labeled direction, uncertain unlabeled patches are introduced into labeled samples together with their pseudo-labels, increasing the exposure of the student to challenging regions. The ablation study evaluates each direction independently and in combination to determine whether the two operations provide complementary benefits.

### 3.7. MSPR/SPCL – làm rõ ranh giới hai thành phần

> MSPR constructs class prototypes by aggregating hierarchical decoder representations and updating the prototypes over time. SPCL uses these prototypes as class-level references for contrastive supervision. To isolate the contribution of multi-scale representation, we compare single-scale and multi-scale prototype construction while keeping the SPCL objective unchanged. To assess the role of prototype geometry, we further compare the proposed SPCL with a standard prototype-based contrastive objective under the same prototype representation.

Bổ sung chi tiết implementation thực tế: decoder levels, resize/concatenation, prototype pooling, confidence filtering, EMA update, projector, anchor/negative criteria và cách xử lý empty class/negative set.

### 3.8. Discussion – bổ sung failure cases và limitations

> Although PUMix achieves strong average performance, its class-wise results indicate that improvements are not uniform across all anatomical structures. In particular, [class names] remain challenging. This may be related to [only insert an explanation supported by qualitative or quantitative analysis]. In addition, PUMix introduces additional training cost due to prototype construction and contrastive learning, while its inference stage uses [confirm the actual inference components]. The current evaluation is limited to ACDC and Synapse; further evaluation across additional datasets and acquisition settings is needed to assess broader generalization.

Không khẳng định nguyên nhân của lỗi Gallbladder/Aorta nếu chưa có hình hoặc phân tích hỗ trợ.

### 3.9. Conclusion – thu hẹp claim

> This study presents PUMix, which combines asymmetric uncertainty-guided data mixing with multi-scale prototype-guided contrastive learning for semi-supervised medical image segmentation. The experiments support the effectiveness of the framework under the evaluated annotation settings. Further work will investigate its robustness across additional datasets, labeled subsets, and imaging conditions.

---

## 4. Các điểm kỹ thuật cần kiểm tra trong code và manuscript

- **Equation (17):** nếu dùng \(c_{\min}(x)\ne\hat Y(x)\), giải thích vì sao điều kiện này chọn được anchor đáng tin; nó không tương đương với \(c_{\max}(x)=\hat Y(x)\).
- **Equation (20):** xác định \(N_A\), \(N_B\), cách lấy negative, số negative trung bình và nguy cơ false negative.
- **Prototype:** Student/Teacher feature nào được dùng; có detach không; EMA update; cách xử lý class không xuất hiện.
- **Inference:** xác nhận Teacher, projector, prototype memory và SPCL có bị loại khỏi inference không.
- **Metrics:** Dice/Jaccard theo volume hay slice; ASD/95HD dùng voxel hay mm; xử lý class absent.
- **Baselines:** cùng patient split, labeled subset, preprocessing và checkpoint-selection principle; nêu rõ sai khác.
- **Statistics:** paired theo cùng test volumes; CI/Std tính đúng đơn vị độc lập.

---

## 5. Những việc chưa cần làm trước submission

Có thể để dành cho vòng review hoặc nghiên cứu tiếp theo:

- Thêm dataset thứ ba hoặc cross-domain benchmark.
- Reproduce đầy đủ CPL/PAMT nếu chi phí quá lớn.
- Sensitivity matrix lớn cho toàn bộ \(K,k,\tau,\beta\).
- Thử nhiều backbone.
- Nhiều chiến lược negative mining ngoài đối chứng chính.
- Nhiều hình t-SNE/UMAP; t-SNE không thay thế metric feature-space định lượng.
- Thiết kế module mới.

---

## 6. Checklist submission

### Protocol và kết quả
- [ ] ACDC checkpoint chọn theo validation Dice.
- [ ] Synapse dùng fixed schedule/checkpoint rule độc lập với test nếu giữ split 18/12.
- [ ] Đã xử lý các kết quả cũ từng chọn theo best test Dice.
- [ ] Patient split và labeled subset được lưu; không có patient leakage.
- [ ] Main results có số training runs và Mean ± Std được mô tả đúng.
- [ ] Metric/statistical code đã được kiểm tra.

### Ablation
- [ ] Table 1: overall component ablation, tên module chính xác.
- [ ] Table 2: AUPM L→U / U→L / full.
- [ ] Table 3: MSPR single-scale / multi-scale.
- [ ] Table 4: Standard contrastive / SPCL geometry-aware.
- [ ] Equation (17), Equation (20) và anchor/negative selection đã được audit.

### Manuscript
- [ ] Abstract/Introduction nêu đúng research gap, không overclaim SOTA.
- [ ] Related Work phân biệt rõ với BCP, CPL và PAMT.
- [ ] Experimental Setup mô tả đúng split, checkpoint rule và seeds.
- [ ] Methodology khớp code.
- [ ] Discussion có failure cases, overhead và limitations.
- [ ] Code, configs, split files và supplementary material nhất quán.

**Nguyên tắc cuối cùng:** mỗi thí nghiệm phải trả lời một câu hỏi khoa học cụ thể. Nếu kết quả không ủng hộ giả thuyết, thu hẹp claim thay vì cố ép diễn giải theo hướng có lợi.
