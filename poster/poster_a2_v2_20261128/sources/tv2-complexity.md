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

Chạy smoke local theo README W2. Chỉ full online runs có URLs mới đủ điều kiện
review để làm evidence poster; `reportable` chưa tự chuyển true sau process exit 0.
