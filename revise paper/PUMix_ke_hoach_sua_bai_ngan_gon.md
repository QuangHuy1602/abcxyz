# PUMix – Kế hoạch sửa bài trước submission

\subsubsection{Patch selection and exchange direction in AUPM}
Table~\ref{tab:pumix_aupm} compares random selection (A1) with entropy ranking (A4) at the same patch count. Both variants use a shared mask for the two directions. A2 and A3 retain the original image and target in the inactive branch, keeping two Student inputs per pair. One-way exchange changes the fraction of ground-truth pixels. The contrastive loss is disabled in all four variants. A check mark denotes an active option and a cross denotes an inactive option throughout Tables~\ref{tab:pumix_aupm}--\ref{tab:pumix_spcl}.

\begin{table}[pos=!htbp]
\centering
\caption{Patch selection and exchange direction in AUPM on ACDC (10\% labeled, 150 epochs).}
\label{tab:pumix_aupm}
\footnotesize
\setlength{\tabcolsep}{3pt}
\renewcommand{\arraystretch}{1.28}
\begin{tabular*}{\linewidth}{@{\extracolsep{\fill}}ccccccccc@{}}
\toprule
\multirow{2}{*}{\textbf{ID}} & \multicolumn{2}{c}{\textbf{Patch selection}} & \multicolumn{2}{c}{\textbf{Direction}} & \multicolumn{4}{c}{\textbf{Segmentation performance}} \\
\cmidrule(lr){2-3}\cmidrule(lr){4-5}\cmidrule(lr){6-9}
& Random & Entropy & UDR & LDH & Dice (\%) $\uparrow$ & Jaccard (\%) $\uparrow$ & ASD $\downarrow$ & 95HD $\downarrow$ \\
\midrule
A1 & \cmark & \xmark & \cmark & \cmark & \PUMixPending & \PUMixPending & \PUMixPending & \PUMixPending \\
A2 & \xmark & \cmark & \cmark & \xmark & \PUMixPending & \PUMixPending & \PUMixPending & \PUMixPending \\
A3 & \xmark & \cmark & \xmark & \cmark & \PUMixPending & \PUMixPending & \PUMixPending & \PUMixPending \\
A4 & \xmark & \cmark & \cmark & \cmark & \PUMixPending & \PUMixPending & \PUMixPending & \PUMixPending \\
\bottomrule
\end{tabular*}
\end{table}

\subsubsection{Feature scales and prototype updates in MSPR}


% PUMIX-CHECK: EMA in I--IV follows the MSPR specification. Verify against the run configurations before submission.
\begin{table}[pos=!htbp]
\centering
\caption{Decoder features and prototype averaging in MSPR on ACDC (10\% labeled).}
\label{tab:ablation_MSPR}
\footnotesize
\setlength{\tabcolsep}{3pt}
\renewcommand{\arraystretch}{1.28}
\begin{tabular*}{\linewidth}{@{\extracolsep{\fill}}ccccccccc@{}}
\toprule
\multirow{2}{*}{\textbf{ID}} & \multicolumn{4}{c}{\textbf{Prototype construction}} & \multicolumn{4}{c}{\textbf{Segmentation performance}} \\
\cmidrule(lr){2-5}\cmidrule(lr){6-9}
& $\mathrm{D}_1$ & $\mathrm{D}_2$ & $\mathrm{D}_3$ & EMA & Dice (\%) $\uparrow$ & Jaccard (\%) $\uparrow$ & ASD $\downarrow$ & 95HD $\downarrow$ \\
\midrule
I & \xmark & \xmark & \cmark & \cmark & 90.18 & 82.28 & 0.76 & 1.33 \\
II & \xmark & \cmark & \cmark & \cmark & 90.21 & 82.33 & 1.45 & 1.41 \\
III & \cmark & \xmark & \cmark & \cmark & 90.58 & 82.92 & 0.68 & 1.28 \\
IV & \cmark & \xmark & \xmark & \xmark & \PUMixPending & \PUMixPending & \PUMixPending & \PUMixPending \\
V & \cmark & \cmark & \cmark & \xmark & \PUMixPending & \PUMixPending & \PUMixPending & \PUMixPending \\
VI & \cmark & \cmark & \cmark & \cmark & 91.08 & 83.75 & 0.40 & 1.00 \\
\bottomrule
\end{tabular*}
\par\smallskip

\end{table}

\begin{figure}[pos=!ht]
% \vspace{-1cm}
\centering
\includegraphics[width=0.95\linewidth]{MSPR_ablation_config.pdf}
\caption{Feature fusion configurations (I--IV), {with} different combinations of decoder layers ($\mathrm{D_1}, \mathrm{D_2}, \mathrm{D_3}$).}
\label{fig:abl_MSPR}
\end{figure}

\subsubsection{Anchor and negative selection in SPCL}
Table~\ref{tab:pumix_spcl} uses standard prototype InfoNCE as the reference (S0). Each eligible pixel is paired with its assigned class prototype and contrasted with the other class prototypes. S0 applies neither confidence nor geometric filtering to anchors. S1 adds the confidence threshold alone. The confidence rule used to estimate MSPR prototypes remains fixed throughout.

S2--S6 use pixel negatives with a fixed sampling budget. Comparing S2 with S3 and S4 with S6 tests the exclusion of anchors assigned to their least similar prototype. Comparing S3 with S6 isolates the additional negative set $\mathcal{N}_B$. S5 replaces the exclusion rule with nearest-prototype agreement, $c_{\max}(x)=\hat{Y}(x)$, while retaining the confidence threshold and both negative sets used in S6. All variants share AUPM, MSPR, the contrastive weight and the temperature.

\begin{table}[pos=!htbp]
\centering
\caption{Anchor filtering and negative selection in SPCL on ACDC (10\% labeled, 150 epochs).}
\label{tab:pumix_spcl}
\footnotesize
\setlength{\tabcolsep}{3pt}
\renewcommand{\arraystretch}{1.28}
\begin{tabular*}{\linewidth}{@{\extracolsep{\fill}}cccccccccc@{}}
\toprule
\multirow{2}{*}{\textbf{ID}} & \multicolumn{3}{c}{\textbf{Anchor filters}} & \multicolumn{2}{c}{\textbf{Pixel negatives}} & \multicolumn{4}{c}{\textbf{Segmentation performance}} \\
\cmidrule(lr){2-4}\cmidrule(lr){5-6}\cmidrule(lr){7-10}
& $\mathrm{conf}>\tau$ & $c_{\min}\ne\hat{Y}$ & $c_{\max}=\hat{Y}$ & $\mathcal{N}_A$ & $\mathcal{N}_B$ & Dice (\%) $\uparrow$ & Jaccard (\%) $\uparrow$ & ASD $\downarrow$ & 95HD $\downarrow$ \\
\midrule
S0 & \xmark & \xmark & \xmark & \xmark & \xmark & \PUMixPending & \PUMixPending & \PUMixPending & \PUMixPending \\
S1 & \cmark & \xmark & \xmark & \xmark & \xmark & \PUMixPending & \PUMixPending & \PUMixPending & \PUMixPending \\
S2 & \cmark & \xmark & \xmark & \cmark & \xmark & \PUMixPending & \PUMixPending & \PUMixPending & \PUMixPending \\
S3 & \cmark & \cmark & \xmark & \cmark & \xmark & \PUMixPending & \PUMixPending & \PUMixPending & \PUMixPending \\
S4 & \cmark & \xmark & \xmark & \cmark & \cmark & \PUMixPending & \PUMixPending & \PUMixPending & \PUMixPending \\
S5 & \cmark & \xmark & \cmark & \cmark & \cmark & \PUMixPending & \PUMixPending & \PUMixPending & \PUMixPending \\
S6 & \cmark & \cmark & \xmark & \cmark & \cmark & \PUMixPending & \PUMixPending & \PUMixPending & \PUMixPending \\
\bottomrule
\end{tabular*}
\end{table}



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
