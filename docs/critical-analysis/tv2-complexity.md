# TV2 — Formulation, complexity và generality của WAT

Nguồn: Wu et al., NeurIPS 2024, Sections 2–3.2, Algorithm 1, Section 5;
[paper](../../papers/wrs-neurips2024.pdf). Đối tượng code: `src/wat/`.

## Ba điểm mạnh có căn cứ

1. **Lựa chọn candidate không cần validation riêng.** Algorithm 1 lấy survival
   ngay từ các bước Passive. Điều này giảm nhu cầu đánh giá từng nghiệm trên
   holdout. Không đồng nghĩa toàn bộ protocol thực nghiệm không dùng test để tuning.
2. **Bộ nhớ không tăng theo độ dài stream khi K,D cố định.** WRS giữ tối đa K
   snapshots, thay vì lưu toàn bộ lịch sử T nghiệm. Đây là bounded theo T,
   không phải constant theo D hoặc K.
3. **Có thể gộp thành một linear predictor.** Simple/weighted average cho một
   vector D chiều. Sau khi tổng hợp, mỗi query chỉ cần một dot-product thay vì
   K classifiers. Cận risk của paper còn đòi i.i.d., convex/bounded loss và các
   điều kiện riêng; không suy ra accuracy luôn tăng hoặc VZ giữ nguyên mọi cận.

Evidence Lab 1 có thể bổ trợ khi chọn poster: xem `results/batch1/run-index.csv`,
`summary.json`, `wilcoxon_stats.json`; mỗi số đưa lên poster phải gắn run URL cụ thể.
Không dùng win count thay cho kết luận ý nghĩa thống kê.

## Formulation cần xem xét

**Survival proxy.** Hinge-loss bằng 0 đòi đúng với đủ margin; khác với chuỗi đúng
0–1 trong validity analysis. Model có classification accuracy tốt nhưng margin
nhỏ có thể có survival ngắn. Do đó survival không là estimator trực tiếp của
accuracy. Dưới drift, survival đo chất lượng quá khứ; W1 do TV1 phụ trách kiểm chứng.

**Exponential weights.** exp(s) tăng tỷ lệ ưu tiên rất nhanh nhưng vẫn ngẫu nhiên.
Nó khuếch đại ảnh hưởng của một chuỗi thuận lợi, không bảo đảm chọn risk nhỏ nhất.
Khi s lớn, công thức trực tiếp overflow; implementation dùng log-race tương đương.
Đây là vấn đề số học triển khai, không phải phản ví dụ cho định lý.

**VZ.** Majority-zero là quyết định theo từng feature, không trực tiếp tối ưu
accuracy hoặc risk. Một feature chỉ xuất hiện trong thiểu số candidate vẫn có
thể hữu ích cho nhóm mẫu hiếm. Zeroing có thể tăng sparsity nhưng làm thay đổi
vector đã averaging; không tự áp Jensen cho vector sau VZ.

## Weakness 2 — Chi phí phụ thuộc chế độ triển khai

Với dense float64, reservoir m<=K cần chính xác 8mD bytes cho riêng weights,
chưa tính active learner, heap, metadata, preprocessing, query và mảng tạm.
Lợi thế bounded-memory không bảo đảm phù hợp RAM hữu hạn khi D lớn.
Ví dụ lý thuyết K=256,D=1,000,000 cần 2.048 GB decimal cho resident vectors.
Đây là phép tính kích thước, không phải số benchmark đo được.

Implementation hiện tại quét m vector khi aggregate: O(mD). P yêu cầu suy luận
trên batch B mẫu có chi phí aggregation O(PmD) cộng dot-product dense O(PBD).
Một lần tổng hợp cuối stream tránh quét lại; vì vậy đây là điểm yếu của cách
vận hành online-anytime với aggregate lại, không phải cận dưới mọi WAT.

Mỗi Aggressive hiện còn kiểm tra/copy vector O(D) và heap O(log K). Passive
không cần sửa reservoir. Chi phí tổng là loss/update learner + O(A(D+log K))
+ O(PKD), A là số Aggressive, cộng dot-product query. Với sparse input, phần
score/update có thể theo nnz, còn resident dense/aggregation vẫn phụ thuộc D.

**Giả thuyết đo được:** tăng K hoặc D làm tăng resident bytes; tăng P làm tăng
aggregate time của bản gốc; tốc độ tổng phụ thuộc tỷ lệ update/query, không chỉ K.

## Future Direction 2 — Running-sum và sparse reservoir

Running-sum giữ tổng các resident: thêm snapshot thì cộng, thay thì trừ old và
cộng new. Simple mean đọc O(D), đổi lại thêm O(D) state và update O(D) mỗi lần
nhận candidate. VZ cần thêm zero counts. Bản thử nghiệm hiện hỗ trợ Simple
Average, Standard/Exponential sampling, VZ; không nhận Weighted Average.
Không quảng cáo tương đương cho cấu hình chưa hỗ trợ. So sánh RNG, candidate
selection và vector output qua tests, chấp nhận sai số cộng trừ floating point.

Sparse reservoir là hướng nghiên cứu tiếp: chỉ có lợi khi snapshots đủ thưa;
metadata/index và union-support khi averaging có thể triệt tiêu lợi thế. Chưa
được benchmark trong W2, không ghi thành cải tiến đã chứng minh.

## Generality và giới hạn bằng chứng

PA learners có Passive rõ; SGD thường không giữ nguyên vector nên cần modified
WAT. Không suy ra tính đúng cho mọi online learner từ kết quả PAC/FSOL. Risk
bounds dưới giả định i.i.d. không tự bao phủ concept drift; xem phần TV1.

W2 là mechanism scaling, dùng PAC C_err=1, WS Standard, AS Simple, VZ off,
EMA gamma=.9, float64; 1024 train samples mỗi workload, query batch 16. Synthetic
sparse Gaussian với nhãn ngẫu nhiên để tạo nhiều candidate, không nhằm chứng minh
classification quality. w8a/real-sim giữ D thật, dùng prefix sau seeded split;
ghi số row thực tế và resident count, không tuyên bố full reproduction dataset.

K={1,4,16,64,256}; D synthetic={300,4096,16384}; predict_every={1,32}; seeds=42–46.
EMA không phụ thuộc K nên chỉ chạy một lần mỗi workload/seed/interval.
Mỗi run process riêng. Tải data/query chuẩn bị trước đo; ghi wall time khi bật
tracemalloc, peak traced allocations và sampled RSS 5ms. Sampling RSS có thể bỏ
lỡ peak ngắn; tracemalloc không đồng nghĩa process RAM. Không ép kết quả speedup.

Các lượt smoke giữ riêng. Kết quả 550 records online đã có trong CSV, xem phần cập nhật dưới đây. `reportable` vẫn False, chưa được tự động coi là evidence đã duyệt.

## Kết quả W2 cập nhật 03/12/2026 — 550 records online

Đã đối chiếu đủ grid: 5 workloads (synthetic D=300/4096/16384, w8a D=300, real-sim D=20958), hai predict intervals 1/32, seeds 42–46; mỗi workload/interval/seed có WAT và Incremental-Sum ở K=1/4/16/64/256, EMA một lần độc lập K. Tổng 550 run URLs duy nhất, 110 nhóm đủ 5 seeds. `completed_online` lấy từ CSV nhóm; chưa mở kiểm tra public ẩn danh.

**Điểm QA chưa đóng:** cả 550 records vẫn có `reportable=False`. Không tự sửa cờ thành True, không coi online đồng nghĩa đã duyệt đủ config/artifact/public access. Kết quả dưới dùng để review số đo đã lưu; trước nộp cần giải thích/đóng gate này và giữ nguyên raw evidence.

### Nguồn gốc reportable=False — đối chiếu code ngày 04/12

Trong [run_scaling_analysis.py](../../experiments/run_scaling_analysis.py), hàm run_suite() gán reportable=False cho mọi row ngay sau benchmark(), đồng thời chỉ status phụ thuộc smoke/full. Nhánh wandb-mode online bổ sung URL và kết thúc run nhưng không đổi cờ reportable. Đây là nguyên nhân kỹ thuật cụ thể khiến cả 550 full records còn False; không phải bằng chứng chúng là smoke, thất bại, hoặc bị một bộ kiểm định tự động loại.

Giữ nguyên CSV lịch sử. Muốn dùng kết quả phải duyệt dữ liệu, config, môi trường, tính hữu hạn, grid năm seeds, ý nghĩa metric và public access riêng rồi ghi nhận kết luận review. Không đổi False thành True chỉ để làm đẹp trạng thái, cũng không yêu cầu chạy lại toàn bộ chỉ vì cờ này. Kiểm tra source đã giải thích được cờ, nhưng chưa đóng thay các bước QA còn lại. Lượt cập nhật này chỉ sửa tài liệu, không sửa runner.

### Bảng chọn lọc (mean ± sample SD, 5 seeds)

Synthetic D=16384, K=256, 1024 train samples, query batch=16, float64, Standard/Simple/no VZ. Thời gian tính bằng giây cho cả run, không phải latency một query.

| predict_every | Phương pháp | Resident MiB | State thêm MiB | Aggregate s | Wall s | 5 W&B URLs |
|---:|---|---:|---:|---:|---:|---|
| 1 | wat | 32.00 | 0.00 | 10.344 ± 0.078 | 10.888 ± 0.089 | [s42](https://forge.coreweave.com/wandb/tienmanhhuynh2307-tr-ng-i-h-c-khoa-h-c-t-nhi-n-hqg-hcm/wrs-reproduction-group8/runs/r853ywzg) · [s43](https://forge.coreweave.com/wandb/tienmanhhuynh2307-tr-ng-i-h-c-khoa-h-c-t-nhi-n-hqg-hcm/wrs-reproduction-group8/runs/6if3a2kh) · [s44](https://forge.coreweave.com/wandb/tienmanhhuynh2307-tr-ng-i-h-c-khoa-h-c-t-nhi-n-hqg-hcm/wrs-reproduction-group8/runs/hf2mjq5f) · [s45](https://forge.coreweave.com/wandb/tienmanhhuynh2307-tr-ng-i-h-c-khoa-h-c-t-nhi-n-hqg-hcm/wrs-reproduction-group8/runs/hni4xd56) · [s46](https://forge.coreweave.com/wandb/tienmanhhuynh2307-tr-ng-i-h-c-khoa-h-c-t-nhi-n-hqg-hcm/wrs-reproduction-group8/runs/eew59k95) |
| 1 | incremental | 32.00 | 0.25 | 0.039 ± 0.004 | 0.648 ± 0.074 | [s42](https://forge.coreweave.com/wandb/tienmanhhuynh2307-tr-ng-i-h-c-khoa-h-c-t-nhi-n-hqg-hcm/wrs-reproduction-group8/runs/3zjgu3jp) · [s43](https://forge.coreweave.com/wandb/tienmanhhuynh2307-tr-ng-i-h-c-khoa-h-c-t-nhi-n-hqg-hcm/wrs-reproduction-group8/runs/pmrhiqgs) · [s44](https://forge.coreweave.com/wandb/tienmanhhuynh2307-tr-ng-i-h-c-khoa-h-c-t-nhi-n-hqg-hcm/wrs-reproduction-group8/runs/ffh5b5ig) · [s45](https://forge.coreweave.com/wandb/tienmanhhuynh2307-tr-ng-i-h-c-khoa-h-c-t-nhi-n-hqg-hcm/wrs-reproduction-group8/runs/j6yemmct) · [s46](https://forge.coreweave.com/wandb/tienmanhhuynh2307-tr-ng-i-h-c-khoa-h-c-t-nhi-n-hqg-hcm/wrs-reproduction-group8/runs/elrd5toe) |
| 1 | ema | 0.00 | 0.00 | 0.016 ± 0.000 | 0.368 ± 0.007 | [s42](https://forge.coreweave.com/wandb/tienmanhhuynh2307-tr-ng-i-h-c-khoa-h-c-t-nhi-n-hqg-hcm/wrs-reproduction-group8/runs/6wifr5h2) · [s43](https://forge.coreweave.com/wandb/tienmanhhuynh2307-tr-ng-i-h-c-khoa-h-c-t-nhi-n-hqg-hcm/wrs-reproduction-group8/runs/95ifkf1p) · [s44](https://forge.coreweave.com/wandb/tienmanhhuynh2307-tr-ng-i-h-c-khoa-h-c-t-nhi-n-hqg-hcm/wrs-reproduction-group8/runs/5hmhj5g4) · [s45](https://forge.coreweave.com/wandb/tienmanhhuynh2307-tr-ng-i-h-c-khoa-h-c-t-nhi-n-hqg-hcm/wrs-reproduction-group8/runs/6jlbwhj0) · [s46](https://forge.coreweave.com/wandb/tienmanhhuynh2307-tr-ng-i-h-c-khoa-h-c-t-nhi-n-hqg-hcm/wrs-reproduction-group8/runs/gawrvyst) |
| 32 | wat | 32.00 | 0.00 | 0.368 ± 0.025 | 0.737 ± 0.072 | [s42](https://forge.coreweave.com/wandb/tienmanhhuynh2307-tr-ng-i-h-c-khoa-h-c-t-nhi-n-hqg-hcm/wrs-reproduction-group8/runs/iumaluq9) · [s43](https://forge.coreweave.com/wandb/tienmanhhuynh2307-tr-ng-i-h-c-khoa-h-c-t-nhi-n-hqg-hcm/wrs-reproduction-group8/runs/nf33pg50) · [s44](https://forge.coreweave.com/wandb/tienmanhhuynh2307-tr-ng-i-h-c-khoa-h-c-t-nhi-n-hqg-hcm/wrs-reproduction-group8/runs/k9y5bkpv) · [s45](https://forge.coreweave.com/wandb/tienmanhhuynh2307-tr-ng-i-h-c-khoa-h-c-t-nhi-n-hqg-hcm/wrs-reproduction-group8/runs/cjueb20q) · [s46](https://forge.coreweave.com/wandb/tienmanhhuynh2307-tr-ng-i-h-c-khoa-h-c-t-nhi-n-hqg-hcm/wrs-reproduction-group8/runs/8cf62ofj) |
| 32 | incremental | 32.00 | 0.25 | 0.001 ± 0.000 | 0.410 ± 0.009 | [s42](https://forge.coreweave.com/wandb/tienmanhhuynh2307-tr-ng-i-h-c-khoa-h-c-t-nhi-n-hqg-hcm/wrs-reproduction-group8/runs/pbyc6yid) · [s43](https://forge.coreweave.com/wandb/tienmanhhuynh2307-tr-ng-i-h-c-khoa-h-c-t-nhi-n-hqg-hcm/wrs-reproduction-group8/runs/9lglviae) · [s44](https://forge.coreweave.com/wandb/tienmanhhuynh2307-tr-ng-i-h-c-khoa-h-c-t-nhi-n-hqg-hcm/wrs-reproduction-group8/runs/ugp8aea9) · [s45](https://forge.coreweave.com/wandb/tienmanhhuynh2307-tr-ng-i-h-c-khoa-h-c-t-nhi-n-hqg-hcm/wrs-reproduction-group8/runs/rxkz1dne) · [s46](https://forge.coreweave.com/wandb/tienmanhhuynh2307-tr-ng-i-h-c-khoa-h-c-t-nhi-n-hqg-hcm/wrs-reproduction-group8/runs/sed4m4kt) |
| 32 | ema | 0.00 | 0.00 | 0.001 ± 0.000 | 0.190 ± 0.003 | [s42](https://forge.coreweave.com/wandb/tienmanhhuynh2307-tr-ng-i-h-c-khoa-h-c-t-nhi-n-hqg-hcm/wrs-reproduction-group8/runs/j83ck0wr) · [s43](https://forge.coreweave.com/wandb/tienmanhhuynh2307-tr-ng-i-h-c-khoa-h-c-t-nhi-n-hqg-hcm/wrs-reproduction-group8/runs/l04575f5) · [s44](https://forge.coreweave.com/wandb/tienmanhhuynh2307-tr-ng-i-h-c-khoa-h-c-t-nhi-n-hqg-hcm/wrs-reproduction-group8/runs/50aebdva) · [s45](https://forge.coreweave.com/wandb/tienmanhhuynh2307-tr-ng-i-h-c-khoa-h-c-t-nhi-n-hqg-hcm/wrs-reproduction-group8/runs/mflabgxd) · [s46](https://forge.coreweave.com/wandb/tienmanhhuynh2307-tr-ng-i-h-c-khoa-h-c-t-nhi-n-hqg-hcm/wrs-reproduction-group8/runs/c360xnwb) |

Resident 32 MiB của WAT và Incremental-Sum chỉ là vector resident. EMA có resident_bytes=0 vì không dùng reservoir; tổng state/RSS của EMA vẫn khác 0. Incremental thêm 0,25 MiB cho sum và zero counts trong implementation này, kể cả khi VZ tắt. Không gọi resident bytes là peak RAM.

Khi predict_every=1, chi phí aggregate lưu trong CSV giảm mạnh ở Incremental-Sum. Khi đọc thưa hơn, khoảng cách wall time thu hẹp. Đây là kết quả của workloads/implementation và môi trường đã đo; không suy ra speedup chung cho mọi workload. Mỗi cấu hình chỉ có một timing mỗi seed, có bật tracemalloc và sampling RSS 5ms, chưa tách overhead đo hoặc lặp timing nhiều lần.

### Hình và truy xuất

- [Resident storage PNG](../../results/lab2/milestone3-review/w2-resident_bytes.png), [SVG](../../results/lab2/milestone3-review/w2-resident_bytes.svg).
- [Aggregate time PNG](../../results/lab2/milestone3-review/w2-aggregate_s.png), [SVG](../../results/lab2/milestone3-review/w2-aggregate_s.svg).
- [110 nhóm đầy đủ và 5 URLs/nhóm](../../results/lab2/milestone3-review/w2-grouped.csv), [source CSV](../../results/lab2/scaling-online/scaling_summary.csv), [environment](../../results/lab2/scaling-online/environment.json).

Hình tập trung synthetic D=16384/predict_every=1 để đọc xu hướng; EMA lặp cùng một số đo độc lập K làm đường tham chiếu, không giả thành 5 cấu hình EMA khác nhau. Trục thời gian tính ms; bảng tính s. Error bars là sample SD giữa seeds. Script `scripts/summarize_milestone3.py` chỉ đọc CSV và vẽ, không train hoặc log W&B.

### Phân biệt hạn chế phương pháp với chi phí triển khai

Hạn chế tài nguyên là dense storage tăng O(KD), dù chặn theo chiều dài luồng T. Quét lại reservoir P lần gây O(PKD) trong implementation hiện tại. Running-sum giảm chi phí đọc nhưng vẫn giữ reservoir O(KD), thêm O(D) state, dời công việc sang insert/replace. Nó không giải quyết riêng độ lệch survival trước drift hoặc mất cân bằng lớp. Sparse reservoir chưa benchmark.

**Phương án poster để Mạnh review:** chọn W1 + W3 vì phản ánh hai giới hạn khác nhau (thành tích quá khứ và lệch mục tiêu lớp hiếm); W2 được giữ đầy đủ trong README và tài liệu này. Đây là lựa chọn biên tập, chưa thay thế xác nhận của nhóm.
