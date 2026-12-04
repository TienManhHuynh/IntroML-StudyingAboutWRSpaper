# TV1 — Phê bình lý thuyết và giả thuyết W1

**Người phụ trách:** Hà Huy Nguyên — 24TNT1, Nhóm 8
**Paper:** *Stabilizing Linear Passive-Aggressive Online Learning with Weighted Reservoir Sampling*, NeurIPS 2024.
**Trạng thái cập nhật 03/12/2026:** Đã tổng hợp W1 từ 450 dòng kết quả, tương ứng 90 paired runs và đủ seeds 42–46. CSV ghi `completed_online` và có URL; đã đối chiếu với run-index nội bộ. Đã mở 10/10 W1 run links dùng trên poster khi chưa đăng nhập; chưa kiểm tra toàn bộ 90 URLs/artifacts. Xem [QA chung](../reviews/milestone3-qa.md). Bản này cập nhật nội dung học thuật; chưa phải xác nhận poster đã đủ điều kiện nộp.

## 1. Ba điểm mạnh của phương pháp

### 1.1. Lựa chọn nghiệm tận dụng thông tin có sẵn trong luồng học

WAT dùng thời gian tồn tại (survival time) của một phiên bản trọng số làm tín hiệu để lấy mẫu. Khi thuật toán nền xử lý một mẫu mà không cần cập nhật, bộ đếm survival tăng. Vì tín hiệu này xuất hiện ngay trong quá trình học, WAT không cần chấm từng nghiệm trên một tập xác thực riêng để quyết định nghiệm nào được đưa vào reservoir. [1, Section 3, Algorithm 1]

Lợi ích là giảm nhu cầu giữ một tập dữ liệu riêng và đánh giá nhiều phiên bản trên tập đó. Tuy nhiên, điều này chỉ nói về cơ chế lựa chọn ứng viên. Nó không có nghĩa các siêu tham số của toàn bộ hệ thống không cần validation, và cũng không bảo đảm survival luôn phản ánh đúng chất lượng trên dữ liệu mới.

**Bằng chứng Lab 1 — ổn định trước nhiễu nhãn.** Trên w8a/PAC, nhiễu nhãn train 30%, accuracy trên test sạch tăng từ **60.23 ± 11.12%** ở Base lên **96.45 ± 0.25%** ở WAT (mean ± sample SD, 5 seeds). Đây là bằng chứng cho ích lợi thực nghiệm của cơ chế lựa chọn/tổ hợp trong cấu hình này, không chứng minh survival luôn là đại diện đúng của risk hoặc tách riêng tác dụng của sampling khỏi averaging. [4] [seed 42](https://forge.coreweave.com/wandb/tienmanhhuynh2307-tr-ng-i-h-c-khoa-h-c-t-nhi-n-hqg-hcm/wrs-reproduction-group8/runs/7mbaow9o) · [seed 43](https://forge.coreweave.com/wandb/tienmanhhuynh2307-tr-ng-i-h-c-khoa-h-c-t-nhi-n-hqg-hcm/wrs-reproduction-group8/runs/ee27xbes) · [seed 44](https://forge.coreweave.com/wandb/tienmanhhuynh2307-tr-ng-i-h-c-khoa-h-c-t-nhi-n-hqg-hcm/wrs-reproduction-group8/runs/2fggi7d1) · [seed 45](https://forge.coreweave.com/wandb/tienmanhhuynh2307-tr-ng-i-h-c-khoa-h-c-t-nhi-n-hqg-hcm/wrs-reproduction-group8/runs/ktsbwxb6) · [seed 46](https://forge.coreweave.com/wandb/tienmanhhuynh2307-tr-ng-i-h-c-khoa-h-c-t-nhi-n-hqg-hcm/wrs-reproduction-group8/runs/ybeulev2)

### 1.2. Giới hạn số nghiệm lưu lại thay vì giữ toàn bộ lịch sử

Reservoir giữ tối đa K phiên bản trọng số. Khi K và số chiều D được cố định, dung lượng lưu các nghiệm không tăng theo chiều dài luồng dữ liệu. Đây là lợi ích so với việc giữ tất cả phiên bản đã xuất hiện để lựa chọn hoặc tổ hợp về sau. [1, Algorithm 1, Section 5]

Cần phân biệt “giới hạn theo chiều dài luồng” với “dùng ít RAM trong mọi tình huống”. Nếu lưu vector đặc, phần trọng số trong reservoir vẫn cần bộ nhớ O(KD). Khi D hoặc K lớn, chi phí này có thể đáng kể. Phân tích và kiểm chứng chi phí tài nguyên thuộc trục W2 của TV2.

**Bằng chứng Lab 1 — sử dụng reservoir hữu hạn.** Trên w8a/PAC, Standard sampling, simple averaging, không VZ, sweep K cho kết quả sau. Điều này cho thấy nhóm đã vận hành các budget hữu hạn; giới hạn dung lượng theo T đến từ Algorithm 1, không được suy ra từ accuracy. CSV Lab 1 không đo peak RAM cho sweep này; không gọi bảng dưới là chứng minh RAM không đổi. [4]

| K | Test accuracy (%) — mean ± 1 SD | W&B của cả 5 seeds |
|---|---:|---|
| 1 | 98.11 ± 0.17 | [seed 42](https://forge.coreweave.com/wandb/tienmanhhuynh2307-tr-ng-i-h-c-khoa-h-c-t-nhi-n-hqg-hcm/wrs-reproduction-group8/runs/7ut8u7ku) · [seed 43](https://forge.coreweave.com/wandb/tienmanhhuynh2307-tr-ng-i-h-c-khoa-h-c-t-nhi-n-hqg-hcm/wrs-reproduction-group8/runs/1l2e2970) · [seed 44](https://forge.coreweave.com/wandb/tienmanhhuynh2307-tr-ng-i-h-c-khoa-h-c-t-nhi-n-hqg-hcm/wrs-reproduction-group8/runs/ekr2beew) · [seed 45](https://forge.coreweave.com/wandb/tienmanhhuynh2307-tr-ng-i-h-c-khoa-h-c-t-nhi-n-hqg-hcm/wrs-reproduction-group8/runs/mu4bufkg) · [seed 46](https://forge.coreweave.com/wandb/tienmanhhuynh2307-tr-ng-i-h-c-khoa-h-c-t-nhi-n-hqg-hcm/wrs-reproduction-group8/runs/lmpnd2nl) |
| 4 | 98.18 ± 0.10 | [seed 42](https://forge.coreweave.com/wandb/tienmanhhuynh2307-tr-ng-i-h-c-khoa-h-c-t-nhi-n-hqg-hcm/wrs-reproduction-group8/runs/kjtivy4r) · [seed 43](https://forge.coreweave.com/wandb/tienmanhhuynh2307-tr-ng-i-h-c-khoa-h-c-t-nhi-n-hqg-hcm/wrs-reproduction-group8/runs/13g8ajc1) · [seed 44](https://forge.coreweave.com/wandb/tienmanhhuynh2307-tr-ng-i-h-c-khoa-h-c-t-nhi-n-hqg-hcm/wrs-reproduction-group8/runs/on2ot5s3) · [seed 45](https://forge.coreweave.com/wandb/tienmanhhuynh2307-tr-ng-i-h-c-khoa-h-c-t-nhi-n-hqg-hcm/wrs-reproduction-group8/runs/0lev4g04) · [seed 46](https://forge.coreweave.com/wandb/tienmanhhuynh2307-tr-ng-i-h-c-khoa-h-c-t-nhi-n-hqg-hcm/wrs-reproduction-group8/runs/85m822o4) |
| 16 | 98.19 ± 0.10 | [seed 42](https://forge.coreweave.com/wandb/tienmanhhuynh2307-tr-ng-i-h-c-khoa-h-c-t-nhi-n-hqg-hcm/wrs-reproduction-group8/runs/dsl12bq8) · [seed 43](https://forge.coreweave.com/wandb/tienmanhhuynh2307-tr-ng-i-h-c-khoa-h-c-t-nhi-n-hqg-hcm/wrs-reproduction-group8/runs/st9p3bb1) · [seed 44](https://forge.coreweave.com/wandb/tienmanhhuynh2307-tr-ng-i-h-c-khoa-h-c-t-nhi-n-hqg-hcm/wrs-reproduction-group8/runs/vwvxnesx) · [seed 45](https://forge.coreweave.com/wandb/tienmanhhuynh2307-tr-ng-i-h-c-khoa-h-c-t-nhi-n-hqg-hcm/wrs-reproduction-group8/runs/df6nkood) · [seed 46](https://forge.coreweave.com/wandb/tienmanhhuynh2307-tr-ng-i-h-c-khoa-h-c-t-nhi-n-hqg-hcm/wrs-reproduction-group8/runs/9ygsanc7) |
| 64 | 98.23 ± 0.12 | [seed 42](https://forge.coreweave.com/wandb/tienmanhhuynh2307-tr-ng-i-h-c-khoa-h-c-t-nhi-n-hqg-hcm/wrs-reproduction-group8/runs/ypocloq6) · [seed 43](https://forge.coreweave.com/wandb/tienmanhhuynh2307-tr-ng-i-h-c-khoa-h-c-t-nhi-n-hqg-hcm/wrs-reproduction-group8/runs/0yufqt5t) · [seed 44](https://forge.coreweave.com/wandb/tienmanhhuynh2307-tr-ng-i-h-c-khoa-h-c-t-nhi-n-hqg-hcm/wrs-reproduction-group8/runs/t2wo8jp4) · [seed 45](https://forge.coreweave.com/wandb/tienmanhhuynh2307-tr-ng-i-h-c-khoa-h-c-t-nhi-n-hqg-hcm/wrs-reproduction-group8/runs/bcdez88c) · [seed 46](https://forge.coreweave.com/wandb/tienmanhhuynh2307-tr-ng-i-h-c-khoa-h-c-t-nhi-n-hqg-hcm/wrs-reproduction-group8/runs/tc9vcnd5) |

Không kết luận tăng K luôn tốt hơn: bảng này chỉ là một dataset/learner và không có kiểm định khẳng định xu hướng tổng quát.

### 1.3. Có thể gộp nhiều nghiệm thành một bộ phân loại tuyến tính

Với simple averaging hoặc weighted averaging, các vector được giữ có thể gộp thành một vector trọng số. Sau khi tổng hợp, mô hình dự đoán bằng một tích vô hướng với vector này, thay vì yêu cầu K bộ phân loại bỏ phiếu riêng trên từng mẫu. [1, Algorithm 1]

Lợi ích này gắn với cấu trúc tuyến tính của mô hình. Việc tổng hợp vector vẫn có chi phí; nếu thực hiện lại mỗi lần yêu cầu suy luận, chi phí đó cần được tính riêng. Ngoài ra, có thể lấy trung bình trọng số không đồng nghĩa accuracy của tổ hợp luôn cao hơn từng mô hình thành phần.

**Bằng chứng Lab 1 — tái sử dụng với learner khác.** Ở w8a/FSOL, cùng mức nhiễu train 30%, accuracy test sạch là **61.07 ± 15.59%** cho Base và **96.55 ± 0.28%** cho WAT. Cùng với PAC ở mục 1.1, kết quả hỗ trợ tính dùng lại được của wrapper trên hai learner đã thử; không suy rộng sang mọi thuật toán online. [4] [seed 42](https://forge.coreweave.com/wandb/tienmanhhuynh2307-tr-ng-i-h-c-khoa-h-c-t-nhi-n-hqg-hcm/wrs-reproduction-group8/runs/p5lz88dq) · [seed 43](https://forge.coreweave.com/wandb/tienmanhhuynh2307-tr-ng-i-h-c-khoa-h-c-t-nhi-n-hqg-hcm/wrs-reproduction-group8/runs/wso6cq8d) · [seed 44](https://forge.coreweave.com/wandb/tienmanhhuynh2307-tr-ng-i-h-c-khoa-h-c-t-nhi-n-hqg-hcm/wrs-reproduction-group8/runs/rwlaj8pu) · [seed 45](https://forge.coreweave.com/wandb/tienmanhhuynh2307-tr-ng-i-h-c-khoa-h-c-t-nhi-n-hqg-hcm/wrs-reproduction-group8/runs/uz26i2mf) · [seed 46](https://forge.coreweave.com/wandb/tienmanhhuynh2307-tr-ng-i-h-c-khoa-h-c-t-nhi-n-hqg-hcm/wrs-reproduction-group8/runs/5twnmf7b)

Tính “một predictor tuyến tính sau aggregation” có căn cứ đại số: `(mean_j w_j)^T x = mean_j (w_j^T x)` với simple averaging, trước VZ; không đồng nhất với majority vote của các nhãn. Đã đối chiếu đường gọi `get_weights()`/`predict()` trong code nhóm. Lab 1 không có phép đo riêng latency suy luận để khẳng định tăng tốc K lần. Ba strengths cần đọc kèm đúng phạm vi bằng chứng, không dùng một chỉ số accuracy để chứng minh chi phí bộ nhớ hay thời gian.

## 2. Giả định và giới hạn của các định lý

### 2.1. Quy ước để đọc các kết quả lý thuyết

- **Rủi ro (risk):** mất mát kỳ vọng trên một mẫu mới. Với mất mát 0–1, đây là xác suất phân loại sai; với hinge loss, đây là hinge loss kỳ vọng, không trực tiếp bằng 1 trừ accuracy.
- **i.i.d.:** các mẫu độc lập và có cùng phân phối. Giả định này cho phép liên hệ quan sát trong luồng với rủi ro trên mẫu mới từ cùng phân phối.
- **Survival trong validity analysis:** số dự đoán đúng liên tiếp trước lỗi đầu tiên khi xét loss 0–1.
- **Survival khi chạy PAC/FSOL trong WAT:** số bước liên tiếp có hinge loss bằng 0. Dự đoán đúng nhưng thiếu margin vẫn có thể dẫn đến cập nhật và kết thúc chuỗi passive.

Sự khác biệt giữa hai cách tính survival cần được nêu khi chuyển từ lập luận lý thuyết sang cách hiện thực. Không mặc định hai đại lượng có cùng giá trị trên mọi luồng. [1, Sections 2–3.2]

### 2.2. Định lý 1 — Chọn nghiệm sống lâu nhất

**Giả định và đối tượng.** Phân tích xét luồng i.i.d., mất mát 0–1 và các nghiệm trong reservoir. Tác giả dùng r_m là cận dưới rủi ro như được định nghĩa trong định lý, và ε là mức chênh lệch rủi ro quan tâm.

**Ý nghĩa.** Định lý đưa ra cận trên cho xác suất nghiệm sống lâu nhất có rủi ro cao hơn nghiệm tốt nhất trong reservoir quá ε. Nó giải thích tại sao survival có thể là tín hiệu hữu ích khi không biết trực tiếp rủi ro thật của các ứng viên.

**Giới hạn.** Đây là bảo đảm xác suất có điều kiện, không phải khẳng định nghiệm sống lâu nhất luôn tốt nhất. Nó cũng so sánh trong tập nghiệm đang xét, không bảo đảm reservoir đã chứa nghiệm tối ưu toàn cục. Các đại lượng liên quan đến rủi ro thật không tự trở thành phép đo quan sát được trong runner. [1, Section 3.2, Theorem 1, Appendix A]

### 2.3. Định lý 2 — Thêm một nghiệm có giúp nhóm tốt hơn?

**Giả định và đối tượng.** Các nghiệm được sắp theo survival giảm dần. Ngoài bối cảnh validity analysis, reservoir được phân thành nhóm tốt có rủi ro trong [r_m, r_m + ε] và nhóm kém trong (r_m + ε, r_m + 3ε]; nhóm kém có ít nhất B nghiệm.

**Ý nghĩa.** Khi chuyển từ B nghiệm sống lâu nhất sang B+1 nghiệm, định lý cho cận dưới xác suất trung bình rủi ro của nhóm không tăng.

**Giới hạn.** Trung bình rủi ro các ứng viên khác với rủi ro của vector trọng số trung bình. Với loss lồi, bất đẳng thức Jensen liên hệ hai đại lượng này, nhưng không tự chứng minh rủi ro của tổ hợp B+1 luôn thấp hơn tổ hợp B. Do đó không dùng định lý để khẳng định tăng K luôn làm accuracy tăng. [1, Section 3.2, Theorem 2]

### 2.4. Định lý 3 — Cận rủi ro của mô hình tổ hợp

**Giả định và đối tượng.** Phần learning bounds xét i.i.d., thời điểm dừng T cố định và loss lồi, bị chặn trên bởi C. Cận còn phụ thuộc số nghiệm trong reservoir, survival tối thiểu và mất mát tích lũy có trọng số theo định nghĩa trong chứng minh.

**Ý nghĩa.** Tác giả liên hệ rủi ro của tổ hợp với các đại lượng của quá trình học, dưới một mức xác suất bảo đảm. Cận này không phải giá trị accuracy đã đo được.

**Điểm cần xem xét.** Hinge loss không tự bị chặn trên trong mọi tình huống. Chuẩn hóa đầu vào giúp kiểm soát độ lớn đặc trưng, nhưng riêng thao tác này chưa đủ để khẳng định một cận C chung nếu chưa kiểm soát trọng số hoặc margin.

Appendix A triển khai chứng minh qua một biến thể giữ các nghiệm có survival đạt ngưỡng, rồi lập luận rằng có thể mở rộng sang cơ chế WRS đầy đủ. Vì vậy, khi đánh giá soundness, cần phân biệt phần đã được trình bày trực tiếp cho biến thể này và bước chuyển sang đúng sampler của Algorithm 1. Bản phân tích này chưa xây dựng phản ví dụ hoặc chứng minh định lý sai. [1, Section 3.2, Theorem 3, Appendix A]

### 2.5. Định lý 4 — So sánh với mô hình tối ưu

**Giả định và đối tượng.** Ngoài điều kiện của learning bounds, tác giả sử dụng cận regret của thuật toán nền và thêm giả định: loss trung bình có trọng số của chuỗi WRS không vượt loss trung bình của thuật toán nền.

**Ý nghĩa.** Cận rủi ro được viết theo rủi ro tối ưu, số hạng regret chia cho T và các số hạng sai số xác suất. Nó nối chất lượng tổ hợp với bảo đảm của thuật toán nền.

**Giới hạn.** Giả định bổ sung về loss cần được kiểm tra hoặc lập luận cho đúng bối cảnh. Một chuỗi passive dài không tự xác định độ lớn của những loss dương còn lại. Khi phân phối đổi, loss quá khứ cũng không tự bảo đảm chất lượng trên phân phối mới. Không diễn giải định lý thành “WAT luôn tốt hơn Base” hoặc “accuracy luôn tăng theo thời gian”. [1, Section 3.2, Theorem 4, Appendix A]

### 2.6. Phạm vi kết luận về soundness

Những nhận xét trên xác định các điều kiện và bước lập luận cần chú ý, chưa phải kết quả kiểm chứng toàn bộ chứng minh. Thí nghiệm drift làm thay đổi phân phối dữ liệu nên không trực tiếp bác bỏ định lý đặt dưới giả định i.i.d. Nó kiểm tra giới hạn triển khai khi điều kiện đó không còn được thỏa mãn.

Tương tự, không tự mở rộng cận cho mọi lựa chọn Exponential weighting, averaging hoặc voting-based zeroing (VZ) nếu chưa đối chiếu đối tượng trong chứng minh. Đặc biệt, VZ làm thay đổi vector sau averaging; bất đẳng thức cho vector trung bình không tự áp dụng nguyên vẹn cho vector sau zeroing.

### 2.7. Ghi nhớ khi trình bày — rà lại 04/12

Ví dụ y=+1, score=0,3 cho dự đoán đúng dấu nhưng hinge loss=0,7. Với runner PAC/FSOL, bước đó kết thúc chuỗi passive. Vì vậy phải nói rõ đang dùng survival theo hinge loss hay survival 0–1 của validity analysis.

Riêng Theorem 4, điều kiện bổ sung có thể viết bằng văn bản: M_WRS / sum_t pi_t <= M_T / T. M_T là loss tích lũy Base, M_WRS là loss tích lũy có trọng số theo proof. Điều kiện này không phải hệ quả tự động của việc có survival dài, vì survival không đo độ lớn các loss dương. Ký hiệu C_loss cho cận trên của loss cần phân biệt với C_err của PA-II. Xem [luồng giải thích](../poster-workshop.md), mục 3.

Phân tích W1 không kết luận định lý sai. Ở synthetic/PAC/abrupt, số 93,59% và 7,36% lần lượt là BA Base và WAT Standard cùng trong đoạn sau drift. Nếu so WAT giữa hai kịch bản thì dùng 98,85% ở nửa sau no-drift với 7,36% sau abrupt drift. Không đổi hai phép so sánh này cho nhau.

## 3. W1 — Reservoir giữ nghiệm cũ khi có concept drift

### 3.1. Vấn đề cần kiểm chứng

Một nghiệm có thể sống lâu vì phù hợp với quy luật dữ liệu ở giai đoạn trước. Khi quy luật thay đổi, thời gian tồn tại đã tích lũy không còn nhất thiết phản ánh chất lượng hiện tại của nghiệm đó.

Cơ chế lấy mẫu của WAT ưu tiên theo survival, không trực tiếp giảm trọng số chỉ vì nghiệm đã cũ. Nếu các nghiệm cũ tiếp tục chiếm phần đáng kể trong reservoir, vector tổ hợp có thể thích nghi chậm dù learner nền đang học theo quy luật mới.

Tác giả đã thừa nhận hạn chế phân phối thay đổi trong Section 5. Đóng góp của thí nghiệm nhóm là thiết kế thí nghiệm để định lượng mức suy giảm, quá trình thay thế nghiệm cũ và khả năng phục hồi; không nhận đây là một hạn chế hoàn toàn mới do nhóm phát hiện. [1, Section 5]

### 3.2. Giả thuyết đo được

Sau drift, WAT có thể giữ một tỷ lệ đáng kể nghiệm được tạo trước thay đổi, đồng thời đạt chất lượng dự đoán sau drift thấp hơn Base, EMA hoặc Moving Average trên cùng luồng dữ liệu.

Giả thuyết này có thể không được hỗ trợ ở một số cấu hình. Nhóm không chọn lại seed hoặc tham số chỉ để tạo đường cong phù hợp với nhận định ban đầu.

### 3.3. Thiết kế kiểm chứng

| Thành phần | Thiết kế trong runner W1 |
|---|---|
| Dữ liệu | Gaussian tổng hợp, w8a và sst2 |
| Đối chứng | Không drift; drift đột ngột; drift từ từ |
| Phương pháp | Base, WAT Standard, WAT Exponential, EMA, Moving Average |
| Thuật toán nền | PAC/PA-II và FSOL |
| Đánh giá | Dự đoán trước, sau đó mới cập nhật trên mẫu vừa nhận |
| Drift đột ngột | Đảo toàn bộ nhãn từ giữa luồng |
| Drift từ từ | Tăng xác suất đảo nhãn từ 0 lên 1 trong đoạn 50–70% luồng |
| Quan sát cơ chế | Tỷ lệ nghiệm sinh trước drift còn được giữ và tuổi trung bình của nghiệm |
| Phạm vi smoke | 1.200 mẫu, seed 42 |
| Phạm vi đã ghi nhận | 90 paired runs, seeds 42–46; mốc drift 3.000, cuối gradual 4.200; phù hợp luồng 6.000 mẫu theo runner |

Trên w8a và sst2, đây là drift nhân tạo bằng thay đổi ngữ nghĩa nhãn trên đặc trưng dữ liệu thật. Không mô tả nó như một biến đổi tự nhiên của dữ liệu gốc. Đảo nhãn còn làm thay đổi tỷ lệ lớp khi dữ liệu lệch lớp; thí nghiệm này chưa cô lập mọi loại distribution shift.

Với sst2, vocabulary được fit bằng train partition của loader; held-out partition được dùng làm pool luồng W1. Cách này tránh học vocabulary từ các văn bản tương lai của chính luồng đang đánh giá. Pool này được tiêu thụ online nên không còn là final test set chưa sử dụng.

Chi tiết tham số, L2 normalization, provenance và phép đo nằm trong [protocol W1](tv1-w1-protocol.md). Các defaults hiện tại là cấu hình stress test, chưa được xác nhận là cấu hình đã tuning tối ưu cho từng dataset. [2]

### 3.4. Cách đọc các chỉ số

**Balanced accuracy** là trung bình recall của hai lớp, giúp tránh việc một mô hình chỉ đoán lớp đông vẫn có accuracy cao. V2 dùng chỉ số này làm tiêu chí phục hồi mặc định. Một cửa sổ không có đủ hai lớp không có balanced accuracy hợp lệ trong protocol của nhóm.

**Thời gian phục hồi** là số mẫu sau cuối transition đến khi balanced accuracy cửa sổ 100 đạt ít nhất 0,8 trong 100 cửa sổ liên tiếp, tất cả nằm hoàn toàn sau transition. Không đạt trong luồng hữu hạn thì ghi chưa quan sát được phục hồi; không thay bằng 0 hoặc loại run đó khi tổng hợp.

Ngưỡng 0,8 là một tiêu chí tuyệt đối, không phải bảo đảm về chất lượng khả dĩ của mỗi dataset. Khi Base trước drift cũng chưa học tốt, việc không đạt ngưỡng này chưa đủ để kết luận riêng WAT thích nghi chậm.

**Tỷ lệ nghiệm cũ (old_fraction)** đếm phần nghiệm trong reservoir được sinh trước lúc drift bắt đầu. Nó không bằng tỷ lệ đóng góp của các nghiệm đó vào từng dự đoán. Quan sát tỷ lệ nghiệm cũ cao cùng chất lượng thấp hỗ trợ cách giải thích W1, nhưng tự nó chưa chứng minh quan hệ nhân quả. [2]

## 4. Hướng phát triển từ W1

### 4.1. Giảm ảnh hưởng của nghiệm theo thời gian

Có thể kết hợp survival với tuổi của nghiệm để giảm ưu tiên những nghiệm được tạo quá xa hiện tại. Mục đích là không để thành tích trong một giai đoạn cũ chi phối reservoir quá lâu khi môi trường thay đổi.

Đánh đổi là nghiệm cũ có thể vẫn hữu ích, nhất là khi quy luật lặp lại. Quên quá nhanh cũng có thể làm mất lợi ích ổn định trên luồng không drift. Đây là hướng đề xuất, chưa được hiện thực hoặc chứng minh hiệu quả trong W1 hiện tại.

### 4.2. Điều chỉnh reservoir khi phát hiện drift

Một hướng khác là dùng tín hiệu thay đổi từ lỗi dự đoán hoặc mất mát gần đây để giảm ảnh hưởng, thay thế một phần hoặc khởi tạo lại reservoir. Không nhất thiết xóa toàn bộ lịch sử sau mỗi cảnh báo.

Đánh đổi gồm báo động giả, phát hiện muộn và chi phí theo dõi. Cần so sánh thêm chất lượng trong luồng không drift để tránh đổi sự ổn định lấy khả năng phản ứng quá nhạy. Đây cũng là hướng phát triển, không phải kết quả cải tiến đã hoàn tất.

Hai hướng này cùng trả lời W1, không phải hai hạn chế độc lập. Đề xuất poster chung chọn W1 + W3 (mất cân bằng lớp/thứ tự gom cụm); dùng hướng quên theo thời gian cho W1 và tín hiệu lựa chọn cân bằng lớp cho W3. W2 được trình bày riêng trong README khi nhóm chốt phương án này.

## 5. Kết quả W1 chính thức và giới hạn kết luận

### 5.1. Phạm vi, nguồn và cách tổng hợp

Nguồn số: [drift-online/drift_summary.csv](../../results/lab2/drift-online/drift_summary.csv), không phải smoke. Có **3 datasets × 2 learners × 3 scenarios × 5 seeds = 90 paired runs**, mỗi run ghi cả 5 phương pháp, thành **450 dòng**, không phải 450 runs độc lập. Đã kiểm tra đủ mọi tổ hợp, không trùng khóa, cùng stream hash giữa các phương pháp/learners của mỗi dataset–scenario–seed và khớp URL/metric trong run-index. [3]

Mỗi số dưới đây là **balanced accuracy tính từ toàn bộ dự đoán thuộc đoạn sau cuối transition của từng seed**, sau đó lấy trung bình và sample SD (`ddof=1`) trên 5 seeds. Không phải trung bình các cửa sổ rolling, không phải accuracy cuối cùng, không phải confidence interval. Kịch bản không drift dùng nửa sau luồng làm đối chứng. Lab 1 dùng test accuracy, Lab 2 dùng prequential balanced accuracy; không đặt hai loại số liệu vào cùng một phép so sánh.

[Grouped CSV đầy đủ](../../results/lab2/tv1-w1-review/grouped.csv) có cả 5 phương pháp, mọi scenario và 5 URL cho mỗi hàng. [Danh sách 90 paired run URLs](../../results/lab2/tv1-w1-review/w1-run-links.csv) ánh xạ dataset/learner/scenario/seed. Các bảng dưới rút gọn còn Base và hai WAT để dễ đọc.

### 5.2. Drift đột ngột trên ba nguồn dữ liệu

| Dataset | Learner | Base (%) | WAT Standard (%) | WAT Exponential (%) |
|---|---|---:|---:|---:|
| synthetic | PAC | 93.59 ± 0.47 | 7.36 ± 7.39 | 6.62 ± 4.49 |
| synthetic | FSOL | 89.36 ± 0.69 | 7.08 ± 7.85 | 4.16 ± 3.80 |
| w8a | PAC | 64.32 ± 1.53 | 26.72 ± 5.64 | 27.79 ± 7.57 |
| w8a | FSOL | 53.46 ± 1.40 | 29.45 ± 3.69 | 30.44 ± 4.45 |
| sst2 | PAC | 53.03 ± 1.35 | 29.25 ± 0.24 | 30.88 ± 1.18 |
| sst2 | FSOL | 49.01 ± 1.54 | 32.76 ± 1.26 | 33.40 ± 1.60 |

**Cách đọc.** Trên synthetic/PAC, WAT Standard thấp hơn Base 86,23 điểm phần trăm sau abrupt drift. Trên real features, chênh lệch cũng xuất hiện nhưng độ mạnh của learner nền không đồng đều: Base FSOL/SST2 sau drift gần mức balanced accuracy 50%. Vì vậy không diễn giải “chưa đạt ngưỡng phục hồi” như bằng chứng WAT là nguyên nhân duy nhất của mọi thất bại.

### 5.3. Đối chứng không drift và drift từ từ

| Learner synthetic | Kịch bản | Base (%) | WAT Standard (%) | WAT Exponential (%) |
|---|---|---:|---:|---:|
| PAC | none | 97.06 ± 0.13 | 98.85 ± 0.33 | 98.89 ± 0.17 |
| PAC | gradual | 94.70 ± 0.65 | 3.00 ± 2.07 | 1.55 ± 0.66 |
| FSOL | none | 96.75 ± 0.23 | 98.84 ± 0.33 | 98.85 ± 0.19 |
| FSOL | gradual | 94.24 ± 0.53 | 1.97 ± 0.40 | 1.62 ± 0.37 |

Trên synthetic không drift, WAT đạt balanced accuracy cao hơn Base trong nửa sau luồng. Khi đổi quy luật, thứ tự đảo chiều mạnh. Đối chứng này giúp tách lợi ích ổn định trên phân phối cố định khỏi yêu cầu thích nghi khi phân phối thay đổi; chưa chứng minh WAT thất bại trong mọi loại drift hoặc mọi lựa chọn tham số.

### 5.4. Phục hồi: giữ cả các lượt chưa đạt ngưỡng

Ở synthetic/abrupt, Base, EMA và Moving Average đạt tiêu chí phục hồi ở **5/5 seeds** cho cả PAC và FSOL; mỗi biến thể WAT đạt **1/5**. Ở synthetic/gradual, ba đối chứng đạt **5/5**, hai WAT **0/5**. Thời gian quan sát sau transition là 3.000 mẫu với abrupt và 1.800 mẫu với gradual. Cửa sổ dài 100, ngưỡng BA 0,8, duy trì 100 cửa sổ liên tiếp; thông số này căn cứ protocol/runner, cần đối chiếu config trên W&B trước khi nộp.

Không tính trung bình thời gian phục hồi chỉ trên seed thành công rồi bỏ các seed censored. Cờ `recovery_applicable=False` của no-drift có nghĩa không áp dụng, không có nghĩa đã phục hồi. Tỷ lệ phục hồi là tóm tắt mô tả của 5 seeds, không phải xác suất đã được ước lượng chính xác cho mọi luồng.

### 5.5. Biểu đồ nhóm tự tạo và traceability

- [Synthetic: không drift / abrupt / gradual](../../results/lab2/tv1-w1-review/w1-synthetic-control-drift.png), [SVG](../../results/lab2/tv1-w1-review/w1-synthetic-control-drift.svg).
- [Real features: abrupt drift](../../results/lab2/tv1-w1-review/w1-real-abrupt.png), [SVG](../../results/lab2/tv1-w1-review/w1-real-abrupt.svg).

Hai hình được vẽ lại từ CSV, font Be Vietnam Pro, palette chung `plot_lab2_style.py`, PNG 300 DPI và SVG. Thanh sai số là ±1 sample SD giữa 5 seeds. Các hình là tóm tắt toàn đoạn; không vẽ thành đường thời gian vì ZIP không chứa `drift_curves.csv` hoặc checkpoints online. Danh sách nguồn theo từng cấu hình nằm trong grouped CSV và evidence matrix; khi đặt hình lên poster phải đặt citation/link cạnh hình.

### 5.6. Giới hạn và việc còn cần QA

- **Quyền công khai:** URL và `completed_online` là metadata trong CSV, chưa được kiểm tra ẩn danh cho toàn bộ 90 runs trong lượt review này; không coi URL tồn tại là bảo đảm ai cũng xem được.
- **Provenance:** environment online ghi commit `ed08094452ed354a34c39ddb91ccf8093830d007`, `git_dirty=true`. Đã đối chiếu toàn bộ source SHA-256 được environment liệt kê với ZIP và khớp. Commit một mình không xác định đầy đủ trạng thái chạy; cần giữ environment, source hash, dataset revisions và artifacts.
- **Artifact thiếu trong ZIP:** không có config/checkpoints/metrics/stream-indices theo từng trial online. Runner khai báo upload chúng dưới artifact `drift-evidence-<run-id>`, nhưng chưa tải lại để xác minh. Chỉ từ summary không xác minh đầy đủ K, learning rate hoặc dựng lại old_fraction theo thời gian. Có ảnh old_fraction được lưu sẵn, nhưng không dùng ảnh để bịa số liệu bảng.
- **Cơ chế và nhân quả:** khoảng cách chất lượng hỗ trợ giới hạn thích nghi của WAT trong stress test này. Để xác nhận “do nghiệm cũ”, cần đối chiếu checkpoints old_fraction trên W&B; để cô lập tác động cần thêm can thiệp như reset/decay/partial replacement. W1 hiện tại chưa chạy can thiệp đó.
- **Tổng quát hóa:** nhãn bị đảo nhân tạo; w8a bị đổi cả tỷ lệ lớp. Không chứng minh drift tự nhiên hay mọi dạng distribution shift đều có cùng kết quả. Defaults stress test chưa được chứng minh tối ưu cho từng dataset.
- **Lý thuyết:** kết quả ngoài i.i.d. xác định ranh giới áp dụng; không bác bỏ Theorems 1–4 trong giả định gốc, không chứng minh Exponential luôn kém Standard.

### 5.7. Kết luận dùng cho poster

Survival quá khứ không bảo đảm thích nghi với phân phối mới. Trong thí nghiệm đảo nhãn với 5 seeds, WAT đạt chất lượng tốt trên Gaussian không drift nhưng suy giảm mạnh sau đổi quy luật, trong khi các đối chứng gần đây học lại tốt hơn. Hướng phát triển là kết hợp survival với quên theo thời gian hoặc thay một phần reservoir khi phát hiện drift; hiệu quả của cải tiến này vẫn là đề xuất cần kiểm chứng.

## 6. Tài liệu tham khảo và nguồn dữ liệu nhóm

[1] S. Wu, F. Lu, E. Raff, and J. Holt, “Stabilizing Linear Passive-Aggressive Online Learning with Weighted Reservoir Sampling,” *Advances in Neural Information Processing Systems*, 2024. Nguồn dùng: Sections 2–3.2, Algorithm 1, Appendix A và Section 5. [Paper trong repo](../../papers/wrs-neurips2024.pdf); [NeurIPS proceedings](https://proceedings.neurips.cc/paper_files/paper/2024/hash/38d88c3296eafb09d3971d091a19cf6b-Abstract-Conference.html).

[2] Nhóm 8, [Protocol W1](tv1-w1-protocol.md), [runner drift](../../experiments/run_drift_analysis.py), [tests W1](../../tests/test_drift.py), [loader](../../src/data/loader.py) và [cấu hình nguồn dữ liệu](../../configs/data_sources.json). Đây là tài liệu và code nhóm tự xây dựng.

[3] Nhóm 8, [kết quả W1 online](../../results/lab2/drift-online/drift_summary.csv), [environment](../../results/lab2/drift-online/environment.json), [run-index Lab 2](../../results/lab2/run-index.csv), [bảng tổng hợp](../../results/lab2/tv1-w1-review/grouped.csv) và [90 run URLs](../../results/lab2/tv1-w1-review/w1-run-links.csv). Nguồn số liệu do nhóm chạy, truy cập 03/12/2026 từ ZIP; quyền public cần QA riêng.

[4] Nhóm 8, [run-index Lab 1](../../results/batch1/run-index.csv) và [summary Lab 1](../../results/batch1/summary.json), suite `noise`/`main`, w8a, seeds 42–46. URLs của cả 5 seeds được ghi ngay cạnh mỗi nhận định ở mục 1. Trích dẫn này không tuyên bố đã hoàn tất mọi dataset của full scope.
