# TV3 — Phê bình lý thuyết & Thí nghiệm W3: Class Imbalance, Non-i.i.d. Clustering và Tuning Policy

**Người phụ trách:** Huỳnh Tiến Mạnh (TV3) — 24TNT1, Nhóm 8
**Paper:** S. Wu, F. Lu, E. Raff, and J. Holt, *Stabilizing Linear Passive-Aggressive Online Learning with Weighted Reservoir Sampling*, NeurIPS 2024 ([paper](../../papers/wrs-neurips2024.pdf)).
**Trạng thái bằng chứng:** Đã hoàn tất chạy **5 seeds (`42–46`) và CSV ghi nhận online lên W&B (`160` runs `completed_online`, tags `lab2-empirical-demo`, `weakness-imbalance`)** tại [imbalance-online](../../results/lab2/imbalance-online/) trên các nguồn Hugging Face đã ghim (`w8a`, `sst2`). Quyền xem public chưa được kiểm tra độc lập trong lượt review này; URLs được lập chỉ mục tại [run-index.csv](../../results/lab2/run-index.csv).

---

## 1. Hạn chế lý thuyết #3 (Weakness #3)

### 1.1. Thiên lệch của tín hiệu Survival dưới dữ liệu mất cân bằng lớp (`95:5`, `99:1`)

Algorithm 1 dùng độ dài chuỗi *passive* liên tiếp `s` (khi hinge loss bằng `0`) làm trọng số lấy mẫu cho reservoir (`s` trong Standard weighting và `exp(s)` trong Exponential weighting). Trên luồng mất cân bằng lớp với tỷ lệ lớp thiểu số `p << 0.5` (ví dụ `p = 0.05` hoặc `p = 0.01`, và `w8a` tự nhiên khoảng `~3%`):

- Trong mô hình minh họa, giữ cố định một vector trọng số, giả sử mọi mẫu lớp đa số đều thỏa margin và mọi mẫu lớp thiểu số đều có hinge loss dương. Nếu các mẫu độc lập từ cùng phân phối và xác suất lớp thiểu số là p, kỳ vọng số bước passive trước loss dương đầu tiên là:
  `E[s] = (1 - p) / p`
  (tức khoảng **19 bước** ở tỷ lệ `95:5` và **99 bước** ở tỷ lệ `99:1`).
- Ngược lại, một nghiệm tập trung học ranh giới cho lớp thiểu số nhưng có margin mỏng trên lớp đa số rất dễ bị ngắt chuỗi *passive* bởi các mẫu đa số dày đặc, nên ít cơ hội tích lũy `s` cao.
- Dưới `exp(s)`, chênh lệch ưu tiên tăng theo hàm mũ: các snapshot phù hợp lớp đa số có thể được ưu tiên mạnh hơn. Đây là cơ chế giả thuyết cần đo thêm, không phải hệ quả chắc chắn của mọi lựa chọn exp(s). Accuracy tổng thể, Minority Recall và Balanced Accuracy có thể đi theo các hướng khác nhau.
- Kết hợp với **Voting-based Zeroing (VZ)**: thao tác đặt về `0` các tọa độ mà đa số tuyệt đối snapshot đều bằng `0` có thể loại các tọa độ chỉ được giữ ở thiểu số snapshot. Giả thuyết cần kiểm tra là các tọa độ đó hữu ích cho lớp hiếm; kết quả hiện có chưa xác định được từng feature bị loại. Quan sát recall giảm cùng sparsity tăng được trình bày ở Suite 1.

### 1.2. Vi phạm giả định i.i.d. trên luồng gom cụm theo lớp (`class_clustered`)

Các cận bảo đảm lý thuyết (Theorems 1–4) đặt trên giả định các mẫu đến **độc lập và cùng phân phối (i.i.d.)** [1, Section 3.2, Appendix A]. Khi luồng dữ liệu có tính tương quan theo thời gian — cụ thể trong kịch bản `class_clustered` gồm các khối thuần một lớp nối tiếp (`majority -> minority -> majority -> minority`):

- Trong các khối dài chỉ toàn mẫu lớp đa số, learner nhanh chóng thỏa mãn margin trên lớp đa số và tích lũy chuỗi *passive* nhân tạo cực dài (`mean_reservoir_survival` tăng vọt gấp nhiều lần so với `natural_iid`).
- Kết quả phù hợp giả thuyết reservoir giữ các snapshot thiên về lớp đa số có survival lớn; chưa có can thiệp riêng để chứng minh cơ chế này là nguyên nhân duy nhất. Ngay cả khi khối lớp thiểu số xuất hiện ở cuối luồng khiến `base` và `ema` cập nhật mạnh theo lớp thiểu số, ensemble của `WAT` vẫn bị chi phối bởi các snapshot đa số cũ trong reservoir, làm **Minority Recall** và **Balanced Accuracy** sụt nghiêm trọng (dù Accuracy tổng trên tập kiểm thử mất cân bằng như `w8a` trông vẫn rất cao `~97.2%`).

### 1.3. Độ nhạy của chính sách chọn tham số Appendix B.2 trên tập test

Appendix B.2 của bài báo chọn siêu tham số dựa trên **ROP trung bình cao nhất trong nhóm top `2.5%` final test accuracy** [1, Appendix B.2]. Cơ chế này:

1. **Dùng chính tập test để chọn siêu tham số**, thay vì tách một tập validation độc lập trên phần dữ liệu huấn luyện.
2. **Chọn cấu hình có ROP lớn nhất trong nhóm accuracy tốt**, theo mô tả Appendix B.2. Nhóm kiểm tra cả cách diễn giải top 2.5% theo rank/ceil và theo biên top_acc−0.025. Chọn bằng test gây nguy cơ thiên lệch đánh giá. Suite 2 đo độ nhạy của khoảng cách WAT−Base theo từng policy, không chứng minh mọi cấu hình hoặc dataset đều bị phóng đại.

---


### Điều kiện và giới hạn bổ sung sau review 03/12

- `E[s]=(1-p)/p` là mô hình hình học cho **nghiệm cố định**, dữ liệu i.i.d., mọi mẫu lớp đông đều có hinge loss=0 và mọi mẫu lớp hiếm đều làm loss dương. Khi learner thay đổi hoặc các margin không thỏa giả định, tham số hình học là xác suất loss dương thực tế, không tự bằng tỷ lệ lớp p. Đây là lập luận của nhóm, không phải Theorem mới của paper.
- Bản thân mất cân bằng lớp vẫn có thể i.i.d. Giới hạn W3 trên poster là **survival và risk theo tần suất không bảo đảm recall lớp hiếm/balanced accuracy**, không phải khẳng định “mất cân bằng làm định lý i.i.d. sai”. Class-clustered là một thử nghiệm riêng phá independence/order.
- Runner tạo 95:5/99:1 bằng lấy mẫu bớt, không lặp dữ liệu. Cả tỷ lệ lớp và số mẫu train thay đổi; chưa có đối chứng giữ cùng sample budget để cô lập hai tác động. Tập test giữ nguyên.
- Kết quả VZ có recall giảm và sparsity tăng là quan sát. Chưa có feature attribution để kết luận chính xác VZ đã xóa đặc trưng của lớp thiểu số.
- Test-guided tuning có nguy cơ thiên lệch đánh giá. Việc “top 2.5%” được diễn giải theo ceil/rank hoặc band là các policy nhóm thử. Không biến khoảng cách đo được ở hai dataset thành kết luận nhân quả/định lượng chung cho mọi paper.
- Bảng trong file này lấy từ grouped CSV cũ của nhóm; bản tái tính SD từ raw ở [w3-grouped.csv](../../results/lab2/milestone3-review/w3-grouped.csv) và [tuning-grouped.csv](../../results/lab2/milestone3-review/tuning-grouped.csv) có đủ URLs 5 seeds. URLs và completed_online không thay thế QA ẩn danh.

## 2. Hướng phát triển tương lai #3 (Future Direction #3)

Gắn trực tiếp với từng cơ chế gây lỗi của Weakness #3:

1. **Class-Balanced / Cost-Sensitive Survival Weighting:** Thay vì đếm chuỗi *passive* đồng nhất trên mọi mẫu, chuẩn hóa hoặc gán trọng số ngược theo tần suất lớp ước lượng trực tuyến (ví dụ nhân mức đóng góp *passive* hoặc ngưỡng margin theo `1 / p_hat(y)`, hoặc chỉ tính một chu kỳ *passive* hoàn chỉnh khi mô hình vượt qua được mẫu của **cả hai lớp**), tránh để chuỗi mẫu đa số liên tiếp thổi phồng `s`.
2. **Minority-Aware VZ Guard:** Chỉ cho phép Voting-based Zeroing đặt `0` một tọa độ nếu xác nhận tọa độ đó không có tần suất xuất hiện khác không cao ở các mẫu lớp thiểu số gần đây, hoặc chỉ bật VZ trên tập đặc trưng có độ phủ đủ lớn giữa hai lớp.
3. **Strict Validation-Only Tuning Protocol:** Tách hẳn tập validation từ dữ liệu huấn luyện (tối ưu theo **Balanced Accuracy** khi bài toán mất cân bằng lớp) thay vì dùng final test accuracy và ROP theo Appendix B.2, bảo đảm đo lường công bằng lợi ích thực sự của WAT.

---

## 3. Bằng chứng thực nghiệm 5 seeds (`w8a`, `sst2`, `seeds 42–46`, online W&B)

Các bảng dưới trích từ kết quả CSV nhóm tại [imbalance_grouped.csv](../../results/lab2/imbalance-online/imbalance_grouped.csv) và [tuning_grouped.csv](../../results/lab2/imbalance-online/tuning_grouped.csv), dùng `K=64`, `gamma=0.9`, cấu hình `PAC`/`FSOL` đã tuning từ Lab 1 (`results/tuning/`). Các run W&B public đại diện (seed 42):

- `w8a` `PAC`: [imbalance_95_5](https://forge.coreweave.com/wandb/tienmanhhuynh2307-tr-ng-i-h-c-khoa-h-c-t-nhi-n-hqg-hcm/wrs-reproduction-group8/runs/dbu2ok9e) · [imbalance_99_1](https://forge.coreweave.com/wandb/tienmanhhuynh2307-tr-ng-i-h-c-khoa-h-c-t-nhi-n-hqg-hcm/wrs-reproduction-group8/runs/nuslax19) · [class_clustered](https://forge.coreweave.com/wandb/tienmanhhuynh2307-tr-ng-i-h-c-khoa-h-c-t-nhi-n-hqg-hcm/wrs-reproduction-group8/runs/8i1tyrbk) · [val_only](https://forge.coreweave.com/wandb/tienmanhhuynh2307-tr-ng-i-h-c-khoa-h-c-t-nhi-n-hqg-hcm/wrs-reproduction-group8/runs/yhiyvm67) · [band_0.025](https://forge.coreweave.com/wandb/tienmanhhuynh2307-tr-ng-i-h-c-khoa-h-c-t-nhi-n-hqg-hcm/wrs-reproduction-group8/runs/l50l4cms)
- `w8a` `FSOL`: [imbalance_95_5](https://forge.coreweave.com/wandb/tienmanhhuynh2307-tr-ng-i-h-c-khoa-h-c-t-nhi-n-hqg-hcm/wrs-reproduction-group8/runs/9nkuan4p) · [imbalance_99_1](https://forge.coreweave.com/wandb/tienmanhhuynh2307-tr-ng-i-h-c-khoa-h-c-t-nhi-n-hqg-hcm/wrs-reproduction-group8/runs/k2477065) · [class_clustered](https://forge.coreweave.com/wandb/tienmanhhuynh2307-tr-ng-i-h-c-khoa-h-c-t-nhi-n-hqg-hcm/wrs-reproduction-group8/runs/qloyk49z) · [val_only](https://forge.coreweave.com/wandb/tienmanhhuynh2307-tr-ng-i-h-c-khoa-h-c-t-nhi-n-hqg-hcm/wrs-reproduction-group8/runs/ty8c3v7d) · [band_0.025](https://forge.coreweave.com/wandb/tienmanhhuynh2307-tr-ng-i-h-c-khoa-h-c-t-nhi-n-hqg-hcm/wrs-reproduction-group8/runs/s99mn2t9)
- `sst2` `PAC`: [imbalance_95_5](https://forge.coreweave.com/wandb/tienmanhhuynh2307-tr-ng-i-h-c-khoa-h-c-t-nhi-n-hqg-hcm/wrs-reproduction-group8/runs/r1if04rm) · [imbalance_99_1](https://forge.coreweave.com/wandb/tienmanhhuynh2307-tr-ng-i-h-c-khoa-h-c-t-nhi-n-hqg-hcm/wrs-reproduction-group8/runs/tsdi6p8g) · [class_clustered](https://forge.coreweave.com/wandb/tienmanhhuynh2307-tr-ng-i-h-c-khoa-h-c-t-nhi-n-hqg-hcm/wrs-reproduction-group8/runs/pz3z20he) · [val_only](https://forge.coreweave.com/wandb/tienmanhhuynh2307-tr-ng-i-h-c-khoa-h-c-t-nhi-n-hqg-hcm/wrs-reproduction-group8/runs/46z28m09) · [band_0.025](https://forge.coreweave.com/wandb/tienmanhhuynh2307-tr-ng-i-h-c-khoa-h-c-t-nhi-n-hqg-hcm/wrs-reproduction-group8/runs/bhxxw6b2)
- `sst2` `FSOL`: [imbalance_95_5](https://forge.coreweave.com/wandb/tienmanhhuynh2307-tr-ng-i-h-c-khoa-h-c-t-nhi-n-hqg-hcm/wrs-reproduction-group8/runs/yuc3lxsn) · [imbalance_99_1](https://forge.coreweave.com/wandb/tienmanhhuynh2307-tr-ng-i-h-c-khoa-h-c-t-nhi-n-hqg-hcm/wrs-reproduction-group8/runs/4zqq1d9a) · [class_clustered](https://forge.coreweave.com/wandb/tienmanhhuynh2307-tr-ng-i-h-c-khoa-h-c-t-nhi-n-hqg-hcm/wrs-reproduction-group8/runs/892deaei) · [val_only](https://forge.coreweave.com/wandb/tienmanhhuynh2307-tr-ng-i-h-c-khoa-h-c-t-nhi-n-hqg-hcm/wrs-reproduction-group8/runs/y0u61wba) · [band_0.025](https://forge.coreweave.com/wandb/tienmanhhuynh2307-tr-ng-i-h-c-khoa-h-c-t-nhi-n-hqg-hcm/wrs-reproduction-group8/runs/pvlcn9tt)

### 3.1. Bảng kết quả Suite 1 — Imbalance & Class-Clustered Stream (Mean ± 1 SD, 5 seeds)

| Dataset | Learner | Scenario | Method | Raw Acc (%) | Balanced Acc (%) | Minority Recall (%) | Mean Survival |
|---|---|---|---|---:|---:|---:|---:|
| `w8a` | `PAC` | `natural_iid` | `base` | 97.40 ± 1.20 | 81.93 ± 5.30 | 65.46 ± 12.16 | — |
| `w8a` | `PAC` | `natural_iid` | `wat-standard` | 98.22 ± 0.08 | 82.09 ± 1.40 | 64.93 ± 2.87 | 12.40 |
| `w8a` | `PAC` | `imbalance_95_5` | `base` | 97.79 ± 0.52 | **85.90 ± 1.40** | **73.26 ± 3.10** | — |
| `w8a` | `PAC` | `imbalance_95_5` | `wat-standard` | 98.06 ± 0.07 | 84.57 ± 1.38 | 70.23 ± 2.82 | 10.09 |
| `w8a` | `PAC` | `imbalance_99_1` | `base` | 97.96 ± 0.17 | **74.45 ± 3.94** | **49.45 ± 8.00** | — |
| `w8a` | `PAC` | `imbalance_99_1` | `wat-standard` | 98.02 ± 0.13 | 72.57 ± 1.07 | 45.52 ± 2.11 | 17.69 |
| `w8a` | `PAC` | `imbalance_99_1` | `wat-exponential` | 98.01 ± 0.12 | 72.31 ± 1.46 | 44.97 ± 2.91 | 46.84 |
| `w8a` | `PAC` | `class_clustered` | `base` | 45.97 ± 4.63 | **71.46 ± 2.29** | **98.57 ± 0.68** | — |
| `w8a` | `PAC` | `class_clustered` | `wat-standard` | 97.26 ± 0.11 | **54.74 ± 0.73** | **9.54 ± 1.46** | **30.73** |
| `w8a` | `PAC` | `class_clustered` | `wat-exponential` | 97.24 ± 0.10 | **54.27 ± 0.46** | **8.58 ± 0.93** | **75.68** |
| `w8a` | `FSOL` | `imbalance_95_5` | `base` | 97.65 ± 0.31 | **87.40 ± 1.43** | **76.51 ± 3.23** | — |
| `w8a` | `FSOL` | `imbalance_95_5` | `wat-standard` | 98.03 ± 0.07 | 84.68 ± 0.74 | 70.49 ± 1.53 | 18.82 |
| `w8a` | `FSOL` | `imbalance_99_1` | `base` | 97.93 ± 0.11 | **73.09 ± 2.10** | **46.68 ± 4.29** | — |
| `w8a` | `FSOL` | `imbalance_99_1` | `wat-standard` | 97.89 ± 0.11 | 70.25 ± 1.02 | 40.86 ± 2.01 | 41.90 |
| `w8a` | `FSOL` | `class_clustered` | `wat-standard` | 97.27 ± 0.08 | 54.94 ± 0.39 | 9.92 ± 0.78 | 120.88 |
| `w8a` | `FSOL` | `class_clustered` | `wat-standard-vz` | 97.18 ± 0.08 | **53.79 ± 1.10** | **7.64 ± 2.20** | 120.88 |
| `sst2` | `PAC` | `natural_iid` | `base` | 86.30 ± 0.61 | 86.02 ± 0.80 | 83.58 ± 2.75 | — |
| `sst2` | `PAC` | `natural_iid` | `wat-standard` | 86.91 ± 0.19 | **86.70 ± 0.21** | **84.93 ± 0.58** | 2.24 |
| `sst2` | `PAC` | `imbalance_95_5` | `base` | 66.66 ± 0.82 | **62.59 ± 1.01** | **27.69 ± 2.49** | — |
| `sst2` | `PAC` | `imbalance_95_5` | `wat-standard` | 62.57 ± 0.42 | 57.81 ± 0.63 | **16.98 ± 1.35** | 3.40 |
| `sst2` | `PAC` | `imbalance_95_5` | `wat-standard-vz` | 62.15 ± 0.48 | 57.32 ± 0.71 | **15.92 ± 1.51** | 3.40 |
| `sst2` | `PAC` | `imbalance_99_1` | `base` | 58.09 ± 0.70 | 52.64 ± 0.52 | 5.79 ± 1.12 | — |
| `sst2` | `PAC` | `imbalance_99_1` | `wat-standard-vz` | 57.22 ± 0.54 | 51.62 ± 0.30 | **3.54 ± 0.62** | 5.26 |
| `sst2` | `FSOL` | `imbalance_95_5` | `base` | 65.19 ± 0.89 | **60.86 ± 1.00** | **23.61 ± 2.07** | — |
| `sst2` | `FSOL` | `imbalance_95_5` | `wat-standard` | 61.87 ± 0.37 | 57.01 ± 0.28 | **15.31 ± 0.50** | 6.90 |
| `sst2` | `FSOL` | `imbalance_95_5` | `wat-standard-vz` | 61.35 ± 0.37 | 56.39 ± 0.31 | **13.84 ± 0.58** | 6.90 |

**Nhận xét chính từ Suite 1:**
- Trên `sst2` (tập test tự nhiên giữ nguyên, gần cân bằng chứ không cố định đúng 50:50), trong cùng cấu hình train `95:5`, `WAT-Standard` thấp hơn Base **10.71 điểm % Minority Recall** với PAC (`27.69% -> 16.98%`) và **8.30 điểm %** với FSOL (`23.61% -> 15.31%`); bật **VZ** làm tụt thêm xuống `15.92%` (PAC) và `13.84%` (FSOL) trong khi độ thưa tăng lên `49.41%` và `64.00%` (chưa có phân tích theo từng feature để khẳng định các tọa độ bị xóa là đặc trưng riêng của lớp thiểu số).
- Trên `w8a` `imbalance_95_5` và `99:1`, `WAT` đạt Raw Accuracy nhỉnh hơn hoặc ngang `Base`, nhưng **Balanced Accuracy và Minority Recall đều thấp hơn `Base`/`EMA`** (`FSOL` `99:1`: BalAcc `73.09% -> 70.25%`, MinRecall `46.68% -> 40.86%`).
- Trên `w8a` `class_clustered`, `mean_reservoir_survival` của `WAT-Standard` tăng từ `12.40` (`natural_iid`) lên `30.73` (PAC) và từ `26.37` lên `120.88` (FSOL); dự đoán nghiêng về lớp đa số tới `99.65%–99.71%` số mẫu test, kéo Minority Recall từ `~98.5%` (`Base`/`EMA` sau khối cuối) xuống chỉ còn **`7.64%–9.92%`**.

### 3.2. Bảng kết quả Suite 2 — Tuning Policy Control (`Validation-only` vs `Appendix B.2`, 5 seeds)

| Dataset | Learner | Policy | Base Acc (%) | WAT Acc (%) | Δ Acc (pp) | Δ Bal Acc (pp) | Δ Min Recall (pp) |
|---|---|---|---:|---:|---:|---:|---:|
| `sst2` | `PAC` | `validation_only_acc` | 85.78 | 86.91 | +1.14 ± 0.51 | +1.22 ± 0.71 | +1.98 ± 3.13 |
| `sst2` | `PAC` | `validation_only_bal_acc` | 85.57 | 86.35 | +0.78 ± 0.69 | +0.86 ± 0.63 | +1.59 ± 2.61 |
| `sst2` | `PAC` | `appendix_b2_ceil` | 85.78 | 86.91 | +1.14 ± 0.51 | +1.22 ± 0.71 | +1.98 ± 3.13 |
| `sst2` | `PAC` | `appendix_b2_band_0.025` | **83.94** | 86.76 | **+2.82 ± 0.55** | **+2.92 ± 0.77** | **+3.76 ± 3.68** |
| `sst2` | `FSOL` | `validation_only_acc` | 85.18 | 86.10 | +0.91 ± 0.86 | +1.11 ± 1.17 | +2.82 ± 4.05 |
| `sst2` | `FSOL` | `appendix_b2_ceil` | 85.29 | 86.37 | +1.08 ± 0.75 | +1.31 ± 0.94 | +3.36 ± 3.17 |
| `sst2` | `FSOL` | `appendix_b2_band_0.025` | **82.94** | 85.56 | **+2.62 ± 0.72** | **+2.73 ± 0.95** | **+3.69 ± 3.48** |
| `w8a` | `PAC` | `validation_only_bal_acc` | 97.92 | 98.24 | +0.31 ± 0.27 | **-1.88 ± 4.05** | **-4.22 ± 8.38** |
| `w8a` | `PAC` | `appendix_b2_band_0.025` | 97.59 | 98.27 | +0.68 ± 0.27 | **-1.87 ± 4.29** | **-4.59 ± 9.06** |
| `w8a` | `FSOL` | `validation_only_bal_acc` | 97.53 | 98.30 | +0.77 ± 0.62 | **-2.24 ± 2.29** | **-5.44 ± 4.80** |
| `w8a` | `FSOL` | `appendix_b2_band_0.025` | **95.87** | 98.10 | **+2.23 ± 0.67** | **-3.24 ± 2.85** | **-9.07 ± 6.55** |

**Nhận xét chính từ Suite 2:**
- Trên `sst2`, policy biên `top_acc - 0.025` nhóm thử để đối chiếu cách diễn giải Appendix B.2 chọn cấu hình `Base` có accuracy thấp hơn khoảng `1.8–2.2` điểm % so với `validation_only`, qua đó **làm khoảng cách đo được lớn hơn trong thử nghiệm này `Δ(WAT - Base)` từ `+0.91..+1.14 pp` lên `+2.62..+2.82 pp`** (gấp ~2.5–3 lần).
- Trên `w8a`, chính sách `appendix_b2_band_0.025` với `FSOL` cho mức tăng raw accuracy lớn hơn trong phép so sánh này (`+2.23 pp` Raw Accuracy), nhưng thực chất **làm Balanced Accuracy giảm `-3.24 pp` và Minority Recall giảm `-9.07 pp`**.

### 3.3. Biểu đồ & Tái tạo

- [Biểu đồ Imbalance PAC (SVG)](../../results/lab2/imbalance-online/plots/w3_imbalance_balanced_recall_pac.svg) · [PNG 300 DPI](../../results/lab2/imbalance-online/plots/w3_imbalance_balanced_recall_pac.png)
- [Biểu đồ Imbalance FSOL (SVG)](../../results/lab2/imbalance-online/plots/w3_imbalance_balanced_recall_fsol.svg) · [PNG 300 DPI](../../results/lab2/imbalance-online/plots/w3_imbalance_balanced_recall_fsol.png)
- [Biểu đồ Tuning Policy Control (SVG)](../../results/lab2/imbalance-online/plots/w3_tuning_policy_comparison.svg) · [PNG 300 DPI](../../results/lab2/imbalance-online/plots/w3_tuning_policy_comparison.png)

Lệnh tái tạo online W&B đã dùng:
```powershell
.\.venv\Scripts\python.exe experiments/run_imbalance_analysis.py --datasets w8a sst2 --learners pac fsol --seeds 42 43 44 45 46 --wandb-mode online --wandb-entity tienmanhhuynh2307-tr-ng-i-h-c-khoa-h-c-t-nhi-n-hqg-hcm --output results/lab2/imbalance-online
.\.venv\Scripts\python.exe scripts/build_lab2_run_index.py
```

---

## 4. Tham chiếu

[1] S. Wu, F. Lu, E. Raff, and J. Holt, "Stabilizing Linear Passive-Aggressive Online Learning with Weighted Reservoir Sampling," *Advances in Neural Information Processing Systems*, 2024.
[2] Nhóm 8, [experiments/run_imbalance_analysis.py](../../experiments/run_imbalance_analysis.py), [tests/test_imbalance.py](../../tests/test_imbalance.py), [imbalance_grouped.csv](../../results/lab2/imbalance-online/imbalance_grouped.csv), [tuning_grouped.csv](../../results/lab2/imbalance-online/tuning_grouped.csv).
