# Luồng giải thích và hỏi chéo — bản nội dung chờ nhóm review

**Cập nhật:** 04/12/2026, dựa trên main a8caf80. Đây là phần lời giải thích để cả nhóm cùng dùng. Nguyên phụ trách chuẩn hóa nội dung và Theory/W1, Tùng review cơ chế/W2 và bố cục, Mạnh review W3 và số liệu. Chưa có xác nhận cả nhóm đã duyệt hoặc đã nói thử.

**Phạm vi hiện tại:** để nguyên poster. Các bản AI/phác thảo giữ riêng chỉ dùng tham khảo, không coi là poster nhóm đã hoàn thiện. W1 + W3 là đề xuất nội dung, chưa phải lựa chọn được cả nhóm chốt. Tên khối và thứ tự dưới đây cần ghép với bố cục do nhóm cùng làm sau này, không mặc định vị trí trái/phải của file trên main.

## 1. Mạch giải thích khoảng 5 phút

Đây là mục tiêu luyện nội bộ, không phải thời lượng giảng viên đã xác nhận. Bấm giờ khi nói, rút câu nếu vượt thời gian. Phần định lý chi tiết, W2, class-clustered và tuning nằm ở phần hỏi đáp, không nhồi tất cả vào lượt nói đầu.

| Thời gian | Nội dung đề xuất | Nguồn kiểm tra |
|---|---|---|
| 0:00–0:45 | Bài toán, passive, snapshot, WRS và predictor | Paper Algorithm 1; src/wat/wat.py |
| 0:45–1:30 | Ba strengths, bằng chứng Lab 1 và phạm vi | tv1-theory.md, mục 1 |
| 1:30–2:50 | W1: đối chứng, metric, kết quả và giới hạn | tv1-theory.md; W1 grouped.csv |
| 2:50–4:10 | W3: chất lượng lớp hiếm và điều kiện mô hình | tv3-imbalance.md; W3 grouped.csv |
| 4:10–5:00 | Hai hướng phát triển, giới hạn và nguồn | README; hai tài liệu phê bình |

### 1.1. Mở bài và cơ chế

“Nhóm em nghiên cứu cách ổn định học trực tuyến của PAC và FSOL. Mỗi mô hình nhận từng mẫu rồi cập nhật. Một mẫu nhiễu có thể làm trọng số đổi mạnh, nên nghiệm ở thời điểm dừng chưa chắc dự đoán tốt.

WAT giữ một số nghiệm trung gian. Khi hinge loss bằng không, bộ đếm survival tăng. Trước lần cập nhật tiếp theo, WAT chụp trọng số cũ và lấy mẫu vào hồ chứa tối đa K nghiệm, với ưu tiên theo survival. Các nghiệm được gộp thành một predictor. Learner nền vẫn học theo quỹ đạo riêng.”

### 1.2. Ba điểm mạnh

“Thứ nhất, WAT tận dụng tín hiệu có ngay trong luồng để chọn nghiệm. Ở w8a/PAC với 30% nhiễu nhãn train, accuracy trên test sạch là 60,23% ở Base và 96,45% ở WAT, trung bình năm seeds. Đây là bằng chứng trong cấu hình thử, không phải WAT luôn thắng.

Thứ hai, số nghiệm giữ lại không vượt K. Bộ nhớ chặn theo độ dài luồng khi K và D cố định, nhưng vector đặc vẫn tốn O(KD).

Thứ ba, cơ chế dùng được với cả PAC và FSOL. Trên FSOL ở cấu hình nhiễu tương tự, accuracy tăng từ 61,07% lên 96,55%. Sau aggregation, dự đoán chỉ dùng một vector tuyến tính.”

### 1.3. W1: khi thành tích quá khứ mất giá trị

“Nghiệm từng sống lâu có còn tốt khi quy luật đổi không? Nhóm dùng luồng Gaussian, có đối chứng không drift và đảo nhãn giữa luồng để tạo drift đột ngột. Mọi phương pháp dự đoán trước, nhận nhãn rồi mới cập nhật, chạy đủ năm seeds.

WAT Standard đạt 98,85% balanced accuracy ở nửa sau luồng không drift. Trong thí nghiệm abrupt drift, BA của WAT là 7,36%, còn Base là 93,59%. Như vậy, 93,59% và 7,36% so hai phương pháp cùng sau drift, không phải hai thời điểm của một mô hình.

Metric là BA trên toàn đoạn sau chuyển đổi, tính riêng từng seed rồi lấy mean và sample SD. Nó không phải accuracy tại mẫu cuối. Đây là drift nhân tạo ngoài điều kiện phân phối cố định, không bác bỏ định lý i.i.d. Hướng đề xuất là giảm ảnh hưởng nghiệm cũ hoặc thay reservoir khi phát hiện drift. Nhóm chưa thử cải tiến đó.”

### 1.4. W3: chất lượng chung và lớp hiếm

“Ngay cả khi phân phối cố định, survival có phản ánh chất lượng lớp hiếm không? Trong một mô hình đơn giản, nghiệm cố định luôn thỏa margin trên lớp đông và luôn có loss dương trên lớp hiếm. Nếu xác suất lớp hiếm là p thì kỳ vọng chuỗi passive là (1-p)/p. Công thức chỉ minh họa dưới các điều kiện vừa nêu.

Nhóm đổi tỷ lệ lớp train SST2 nhưng giữ nguyên test. Ở tỷ lệ train 95:5, minority recall là 27,69% với Base và 16,98% với WAT Standard. Cả hai đều thấp hơn đối chứng tự nhiên, và WAT thấp hơn Base trong cấu hình này.

Một phân phối lệch lớp vẫn có thể i.i.d. Vấn đề là chất lượng theo tần suất không bảo đảm recall lớp hiếm. Undersampling cũng làm giảm số mẫu train, nên chưa tách được hai tác động. Hướng đề xuất là tín hiệu chọn nghiệm xét cả hai lớp, sau đó đo đánh đổi với accuracy.”

### 1.5. Kết bài

“Survival hữu ích nhưng phụ thuộc bối cảnh. Nhóm đã định lượng giới hạn khi quy luật đổi và khi cần chất lượng trên lớp hiếm. Hai hướng cải tiến vừa nêu mới là đề xuất.

W2 về RAM và aggregation nằm trong README. Running-sum giảm việc quét lại khi đọc, còn reservoir vẫn cần O(KD). Mỗi kết quả đều có đường dẫn tới các run và bảng năm seeds để kiểm tra.”

## 2. Hỏi chéo vai — ai cũng cần trả lời

| Câu hỏi | Trả lời ngắn, đúng phạm vi |
|---|---|
| PAC/PA-II cập nhật thế nào? | Hinge loss l=max(0,1−y wᵀx). Nếu l>0, τ=l/(||x||²+1/(2C)), w←w+τ yx. C>0. Nếu thêm bias feature thì norm phải tính cả tọa độ đó. |
| FSOL khác PAC ở đâu? | FSOL tích lũy vector theta rồi soft-threshold để tạo w thưa, thay vì chỉ cập nhật trực tiếp w như PA-II. Đối chiếu đúng thứ tự theta, eta, lambda trong `src/models/fsol.py`, không học thuộc công thức khác convention. |
| Passive là phân loại đúng? | Chưa đủ. PAC/FSOL passive khi hinge loss=0, tức đúng với margin ít nhất 1. |
| Reservoir chứa mẫu dữ liệu hay trọng số? | Chứa các snapshot trọng số, không phải replay buffer giữ training examples. |
| WAT có feedback ensemble vào Base không? | Không. Learner nền tiếp tục trajectory riêng, WAT tổng hợp để dự đoán. |
| Standard và Exponential khác gì? | Tín hiệu lấy mẫu lần lượt theo survival và exp(survival). exp(s) không phải decay theo tuổi và không bảo đảm tốt hơn. |
| Tránh tràn exp bằng cách nào? | Implementation xử lý trọng số/race trong log-space. Đó là ổn định số học, không phải thay đổi ý nghĩa lý thuyết. |
| VZ là bỏ phiếu nhãn? | Không, là zeroing từng tọa độ theo đa số snapshot có tọa độ bằng 0. Nó thay đổi vector sau averaging. |
| Theorem 1 nói gì? | Cận xác suất nghiệm survival dài nhất kém nghiệm risk thấp nhất trong reservoir quá epsilon, có điều kiện; không phải tối ưu toàn cục. |
| Theorem 2 có cho accuracy tăng theo K? | Không. Đối tượng là trung bình risk của top-survival candidates. Không tự bằng risk của vector trọng số trung bình. |
| Theorem 3 cần gì? | Bối cảnh i.i.d., thời điểm T cố định, loss lồi và bị chặn; cận theo reservoir/survival và cumulative loss. Hinge loss không tự có cận chung chỉ vì chuẩn hóa x. |
| Theorem 4 cần thêm gì? | Ngoài i.i.d., loss lồi và bị chặn, thời điểm T cố định và regret bound, cần M_WRS / sum(pi_t) <= M_T / T. M_WRS là loss tích lũy có trọng số trong proof, khác tổng lỗi 0–1. Survival dài không tự chứng minh bất đẳng thức này. [1, Thm. 4; App. A] |
| W3 imbalance có phá i.i.d. không? | Không nhất thiết. Một phân phối lệch lớp vẫn có thể i.i.d. Vấn đề ở poster là mục tiêu risk theo tần suất không bảo đảm recall thiểu số. Class-clustered là thử nghiệm riêng phá cấu trúc i.i.d. |
| W1 bao nhiêu runs? | 90 paired runs, mỗi run 5 methods, nên summary 450 hàng. |
| W3 vì sao 480 hàng mà 160 runs? | 80 runs imbalance ghi 5 methods =400 hàng; 80 runs tuning có một hàng so sánh mỗi run. |
| W2 vì sao 550 runs? | 5 workloads ×2 intervals ×5 seeds ×(5 K ×2 WAT implementations +1 EMA). EMA độc lập K. |
| Tại sao hai cột dùng hai metric? | W1 đo BA prequential trên toàn đoạn; W3 đo minority recall ở test riêng. Mỗi trục trả lời câu hỏi riêng, không lấy hai trị số so trực tiếp. |
| ± trên poster là gì? | Sample SD của 5 seeds, ddof=1. Không phải CI hoặc sai số so với paper. |
| Có loại seed WAT không hồi phục không? | Không loại seed chưa hồi phục. Báo số hồi phục/tổng số seeds và thời hạn quan sát. Nếu ghi mean thời gian chỉ trong nhóm hồi phục thì phải ghi rõ đó là trung bình có điều kiện, không đại diện tất cả seeds. Không gán thời gian thiếu bằng 0. |
| O(KD) có nghĩa RAM luôn nhỏ? | Không. K và D lớn vẫn tốn RAM lớn. Dtype float64, m resident cần 8mD bytes cho trọng số, chưa tính heap/Base/query/mảng tạm. |
| Running-sum giảm bộ nhớ reservoir? | Không. Vẫn O(KD), thêm O(D) cho accumulator/zero counts. Nó giảm quét lại khi đọc, dời chi phí sang thay snapshot. |
| Incremental hỗ trợ Weighted Average? | Implementation đối chứng hiện chỉ Simple Average, có Standard/Exponential sampler và VZ. Không quảng cáo cho Weighted Average chưa hỗ trợ. |
| Resident=0 ở EMA có phải EMA không dùng RAM? | Không. EMA không có reservoir nên cột resident bằng 0; có vector EMA và learner state riêng. |
| Tracemalloc có phải peak RSS? | Không. Nó đo traced allocations; RSS đo bộ nhớ tiến trình. RSS lấy mẫu 5ms có thể bỏ lỡ peak ngắn. |
| W2 có cho mọi tình huống speedup? | Không. Phụ thuộc K,D,lịch predict/update và overhead đo. Runner hiện gán reportable=False cố định cho cả smoke và full; cờ này không phải kết quả kiểm định. Giữ raw và duyệt config/public access riêng. Xem tv2-complexity.md. |
| Hai future directions đã triển khai? | Chưa triển khai decay/class-aware selection trong lượt thử. Incremental-Sum W2 là đối chứng implementation khác với hai đề xuất đó. |
| Lab 1 tái hiện đủ 16 datasets chưa? | Chưa. Repo ghi 8/16 Batch 1, còn bộ lớn planned. Giải thích giới hạn tài nguyên/phạm vi minh bạch. |
| So code tác giả tìm thấy gì? | Bốn điểm theo đối chiếu Lab 1 của nhóm: top 2.5% theo rank/ceil khác biên top_acc−0.025; mẫu số norm có/không tọa độ bias +1; ngưỡng loss>1e−4; sign(0)=0 khác tie -> +1. Không khẳng định từng yếu tố đã được tách nhân quả; xem bảng trong academic-review-2026-12-04.md. |
| ROP đo gì, có thể âm không? | ROP = mean_t(max_{s<=t} accuracy_base(s) − accuracy_method(t)) trên cùng lưới checkpoint. Oracle là cumulative maximum của Base, không phải accuracy cuối. Giá trị âm nghĩa là phương pháp tốt hơn oracle proxy đủ để trung bình chênh lệch âm. Không cắt âm về 0. [1, Sec. 4; App. B.3] |
| Có chứng minh VZ xóa đặc trưng thiểu số? | Chưa có phân tích theo từng feature. Recall giảm cùng sparsity tăng không đủ xác nhận đặc trưng cụ thể nào bị mất. |
| Sample count W3 có giữ nguyên không? | Không. Undersampling tạo 95:5/99:1 làm đổi kích thước train. Cần đối chứng cùng sample budget để tách ảnh hưởng. |
| URL công khai đã đủ chưa? | Truy cập và metric cần QA riêng theo từng link. Xem `docs/reviews/milestone3-qa.md`, không dựa vào cờ online một mình. |

## 3. Phần Theory cần hiểu trước khi hỏi chéo

### 3.1. Đúng nhãn và passive khác nhau thế nào?

Ví dụ minh họa: y=+1, score=w^T x=0,3. Mô hình dự đoán đúng dấu nhưng hinge loss=max(0,1−0,3)=0,7, nên vẫn aggressive. Trong code PAC/FSOL, chỉ loss=0 mới tăng survival. Trong validity analysis của Theorems 1–2, tác giả dùng loss 0–1 và chuỗi phân loại đúng. Không chuyển bảo đảm giữa hai định nghĩa mà bỏ qua sự khác nhau này.

### 3.2. Tóm ý Theorems 1–4 để trả lời

| Định lý | Hứa điều gì? | Điều kiện cần nói rõ | Điều không suy ra |
|---|---|---|---|
| 1 | Cận xác suất nghiệm sống lâu nhất kém nghiệm có risk thấp nhất trong reservoir quá epsilon | i.i.d., loss 0–1, r_m là cận dưới risk | Không bảo đảm nghiệm tốt nhất toàn cục đã nằm trong hồ chứa |
| 2 | Cận dưới xác suất trung bình risk của top B+1 không lớn hơn top B | Chia nhóm risk [r_m,r_m+epsilon] và (r_m+epsilon,r_m+3epsilon], nhóm kém có ít nhất B nghiệm | Không khẳng định accuracy của vector trung bình tăng theo K |
| 3 | Cận risk của vector tổ hợp từ loss tích lũy và survival | i.i.d., T cố định, loss lồi và bị chặn C_loss; proof định nghĩa trọng số pi_t | Hinge loss không tự bị chặn chỉ nhờ chuẩn hóa x; proof minh họa qua biến thể ngưỡng survival |
| 4 | Nối cận risk WRS với risk tối ưu và regret của learner nền | Các điều kiện trên, regret bound và M_WRS/sum(pi_t) <= M_T/T | Survival dài không tự chứng minh điều kiện loss bổ sung, không có bảo đảm WAT luôn thắng |

Ký hiệu C_loss ở đây dùng cho cận trên của loss, để phân biệt C_err là tham số PA-II. M_T là loss tích lũy Base; M_WRS là tổng loss có trọng số theo proof. Không thay chúng bằng accuracy hay đếm số lần cập nhật. Nguồn: paper Section 3.2 và Appendix A, PDF trang 6–7, 14–19.

### 3.3. Thêm ba câu cần trả lời được

- **Vì sao i.i.d. xuất hiện?** Nó cho phép nối loss trên luồng với kỳ vọng trên mẫu mới cùng phân phối. Regret của learner trên một chuỗi và risk tổng quát hóa là hai đối tượng khác nhau.
- **Vì sao Jensen chưa đủ?** Với loss lồi, risk của vector trung bình không vượt trung bình risk các vector. Điều này không tự xếp thứ tự hai tổ hợp kích thước B và B+1, cũng không tự bao phủ vector đã bị VZ thay đổi.
- **Vì sao Theorem 4 cần giả định thêm?** Survival đo khoảng không có loss, không đo độ lớn những loss dương còn lại. Phải có điều kiện so sánh loss trung bình có trọng số, không chỉ dựa vào trực giác sống lâu.

## 4. Quy tắc đọc số và các lỗi cần tránh

| So sánh | Cách nói đúng |
|---|---|
| W1 Gaussian/PAC 93,59% và 7,36% | Base và WAT Standard cùng trong đoạn sau abrupt drift |
| W1 WAT 98,85% và 7,36% | WAT ở hai kịch bản không drift và abrupt drift, cùng cách đo đoạn sau |
| W3 SST2/PAC 27,69% và 16,98% | Minority recall của Base và WAT Standard trong train 95:5, test giữ nguyên |
| w8a class-clustered | Bằng chứng bổ sung ở README/tv3-imbalance.md, chỉ chỉ tay vào hình khi hình đó thực sự được nhóm đưa vào bản cuối |
| Tuning control | Phần mở rộng khi hỏi, không nói rằng biểu đồ SST2 95:5 đã kiểm chứng tuning |
| ± | Sample SD giữa năm seeds, không phải CI hoặc độ lệch với paper |
| Seed chưa hồi phục | Giữ censored, báo số hồi phục/tổng số và thời hạn quan sát; không thay missing bằng 0 |

Theo summary W1, synthetic/PAC/abrupt có Base hồi phục 5/5 seeds và WAT Standard 1/5 trong thời hạn quan sát 3.000 mẫu. Không lấy một seed hồi phục làm thời gian trung bình đại diện cả WAT. No-drift không có recovery để chấm thành công/thất bại. Chi tiết và nguồn: tv1-theory.md và results/lab2/tv1-w1-review/grouped.csv.

## 5. Chạy thử và ghi nhận review

Một người nói toàn mạch, hai người còn lại hỏi. Đổi vai để mỗi người đều trả lời được cả W1/W2/W3. Khi nhóm bắt đầu ghép poster, người review ghi cụ thể khối nào, câu nào và bảng/hình nào cần sửa. Chưa đánh dấu đã duyệt chỉ vì tài liệu đã được soạn.

| Nội dung cần xác nhận | Người kiểm tra theo phần | Trạng thái |
|---|---|---|
| Theory/W1, ranh giới Theorems 1–4 và metric | Nguyên | Chờ người phụ trách đọc và xác nhận |
| Cơ chế WAT/W2, chi phí và nghĩa của reportable | Tùng | Chờ người phụ trách đọc và xác nhận |
| W3, tuning, nguồn số và QA link | Mạnh | Chờ người phụ trách đọc và xác nhận |
| Lựa chọn W1+W3, bố cục phù hợp lời giải thích | Cả nhóm | Chưa chốt |
| Mỗi người nói thử khoảng năm phút, hỏi chéo | Cả nhóm | Chưa diễn ra trong lượt này |

Phân công và checklist chi tiết: [milestone3-remaining-tasks.md](milestone3-remaining-tasks.md). Lịch thi, giờ nói và yêu cầu in/treo A2 phải đối chiếu thông báo môn.
