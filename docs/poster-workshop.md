# Poster Workshop — Luồng trình bày và hỏi chéo vai

Bản tổng hợp 03/12/2026 để Mạnh review. Poster chọn W1 + W3, W2 nằm README. Mục tiêu khoảng 5 phút là kế hoạch luyện nội bộ, không tự coi là thời lượng giảng viên bắt buộc. Mỗi người phải giải thích được toàn bài.

## 1. Mạch trình bày khoảng 5 phút

| Thời gian | Chỉ vào đâu | Nội dung |
|---|---|---|
| 0:00–0:45 | Bài toán và sơ đồ WAT | Tại sao nghiệm cuối nhạy với nhiễu; survival, snapshot, reservoir, predictor |
| 0:45–1:30 | Ba strengths | Nêu đúng metric và phạm vi bằng chứng Lab 1 |
| 1:30–2:50 | W1 và biểu đồ trái | Giả định phân phối cố định, phép đảo nhãn, control, kết quả, hướng quên |
| 2:50–4:10 | W3 và biểu đồ phải | Risk theo tần suất, recall lớp hiếm, thay tỷ lệ train, giới hạn do sample count |
| 4:10–5:00 | Hai hướng phát triển và nguồn | Hai đề xuất chưa chạy, W2 ở README, giới hạn và truy xuất |

Đọc thử và bấm giờ, điều chỉnh tốc độ nói của nhóm. Không đọc nguyên bảng số. Người trình bày chỉ vào hai tình huống so sánh trong mỗi biểu đồ, rồi giải thích ý nghĩa.

### Mở bài và cơ chế

“Nhóm em nghiên cứu cách ổn định học trực tuyến của PAC và FSOL. Hai mô hình này nhận từng mẫu rồi cập nhật. Một mẫu nhiễu có thể làm trọng số đổi mạnh, nên nếu dừng ở thời điểm không thuận lợi, nghiệm cuối chưa chắc là nghiệm dự đoán tốt.

WAT tận dụng các nghiệm đã xuất hiện. Khi mô hình không cần cập nhật, bộ đếm survival tăng. Trước lần cập nhật tiếp theo, nhóm chụp nghiệm cũ và dùng survival làm trọng số lấy mẫu vào reservoir tối đa K nghiệm. Sau đó các trọng số được gộp thành một bộ dự đoán. Với implementation này, passive nghĩa là hinge loss bằng không, không chỉ là dự đoán đúng nhãn.”

### Ba điểm mạnh

“Điểm mạnh đầu tiên là có thể ổn định trước nhiễu. Lab 1 trên w8a/PAC với 30% nhiễu nhãn train cho accuracy test sạch khoảng 60,23% ở Base và 96,45% ở WAT, trung bình 5 seeds. Thứ hai là chủ động giới hạn số nghiệm lưu. Đây là giới hạn theo chiều dài luồng khi K và D cố định; RAM vẫn tăng theo KD. Thứ ba là cơ chế dùng lại được với FSOL và gộp các trọng số tuyến tính. Kết quả FSOL trong cấu hình nhiễu tương tự cũng cải thiện. Các số này không chứng minh WAT tốt hơn trong mọi môi trường.”

### W1: survival quá khứ có thể lỗi thời

“Nhóm đặt câu hỏi: nghiệm sống lâu trên quy luật cũ có còn hữu ích khi quy luật đổi không? Các cận risk trong paper cần phân phối cố định. Nhóm tạo luồng Gaussian, giữ đối chứng không drift rồi đảo nhãn giữa luồng để tạo drift đột ngột. Từng phương pháp dự đoán trước khi thấy nhãn, rồi mới cập nhật, với 5 seeds.

Ở cột không drift, WAT tốt hơn Base trong đoạn được đánh giá. Sau drift, PAC nền đạt balanced accuracy khoảng 93,59% còn WAT Standard khoảng 7,36%. EMA được đưa vào làm đối chứng dùng thông tin gần đây. Bảng dưới ghi mean và độ lệch chuẩn giữa seeds, không phải khoảng tin cậy. Kết quả cho thấy lợi ích ổn định trên dữ liệu cũ không tự bảo đảm khả năng thích nghi.

Đây là đảo nhãn nhân tạo, không bác bỏ định lý i.i.d. Để kết luận riêng nghiệm cũ gây ra khoảng cách, cần kiểm tra lịch sử reservoir và thêm can thiệp như reset hoặc decay. Hướng nhóm đề xuất là giảm ảnh hưởng của nghiệm theo thời gian hoặc thay một phần reservoir khi có tín hiệu drift.”

### W3: chất lượng chung có thể che khuất lớp hiếm

“W3 hỏi một vấn đề khác: survival có đại diện cho chất lượng của lớp hiếm không? Một nghiệm thường đúng với lớp đông có thể sống lâu dù sai ở lớp hiếm. Trong mô hình đơn giản với nghiệm cố định, mọi mẫu đa số thỏa margin và mọi mẫu thiểu số gây loss dương, kỳ vọng chuỗi passive là (1-p)/p. Công thức này chỉ là minh họa có điều kiện, không áp dụng cho mọi learner đang cập nhật.

Nhóm thay tỷ lệ lớp train SST2 nhưng giữ tập test. Ở train 95:5, minority recall của PAC nền là khoảng 27,69%, WAT Standard là 16,98%. VZ được giữ trong hình để thấy ảnh hưởng của zeroing. Cả Base và WAT đều giảm khi train lệch lớp, nhưng WAT giảm thêm trong cấu hình này.

Runner lấy mẫu bớt để tạo tỷ lệ nên số mẫu train cũng thay đổi. Vì vậy nhóm chưa cô lập hoàn toàn hai tác động. Hướng tiếp theo là một tín hiệu lựa chọn xét đủ cả hai lớp, rồi kiểm tra đánh đổi với accuracy chung.”

### Kết bài

“Qua hai trục này, nhóm xem survival là tín hiệu hữu ích có điều kiện. Khi môi trường đổi hoặc mục tiêu đòi chất lượng trên lớp hiếm, cần thêm cơ chế phù hợp. Hai hướng sửa trên poster mới là đề xuất, chưa có số liệu chứng minh hiệu quả. Phần W2 về RAM và aggregation nằm trong README: nhóm có đối chứng running-sum, đồng thời phân biệt giới hạn O(KD) của storage với cách quét lại O(PKD) của implementation. Các link cạnh hình dẫn từng seed để truy xuất số liệu.”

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
| Theorem 4 cần thêm gì? | Regret bound của learner nền và điều kiện so sánh loss trung bình có trọng số WRS với loss Base. Không đọc thành WAT luôn tốt hơn. |
| W3 imbalance có phá i.i.d. không? | Không nhất thiết. Một phân phối lệch lớp vẫn có thể i.i.d. Vấn đề ở poster là mục tiêu risk theo tần suất không bảo đảm recall thiểu số. Class-clustered là thử nghiệm riêng phá cấu trúc i.i.d. |
| W1 bao nhiêu runs? | 90 paired runs, mỗi run 5 methods, nên summary 450 hàng. |
| W3 vì sao 480 hàng mà 160 runs? | 80 runs imbalance ghi 5 methods =400 hàng; 80 runs tuning có một hàng so sánh mỗi run. |
| W2 vì sao 550 runs? | 5 workloads ×2 intervals ×5 seeds ×(5 K ×2 WAT implementations +1 EMA). EMA độc lập K. |
| Tại sao hai cột dùng hai metric? | W1 đo BA prequential trên toàn đoạn; W3 đo minority recall ở test riêng. Mỗi trục trả lời câu hỏi riêng, không lấy hai trị số so trực tiếp. |
| ± trên poster là gì? | Sample SD của 5 seeds, ddof=1. Không phải CI hoặc sai số so với paper. |
| Có loại seed WAT không hồi phục không? | Không. Recovery censored phải được giữ; không tính mean chỉ trên seed thành công. |
| O(KD) có nghĩa RAM luôn nhỏ? | Không. K và D lớn vẫn tốn RAM lớn. Dtype float64, m resident cần 8mD bytes cho trọng số, chưa tính heap/Base/query/mảng tạm. |
| Running-sum giảm bộ nhớ reservoir? | Không. Vẫn O(KD), thêm O(D) cho accumulator/zero counts. Nó giảm quét lại khi đọc, dời chi phí sang thay snapshot. |
| Incremental hỗ trợ Weighted Average? | Implementation đối chứng hiện chỉ Simple Average, có Standard/Exponential sampler và VZ. Không quảng cáo cho Weighted Average chưa hỗ trợ. |
| Resident=0 ở EMA có phải EMA không dùng RAM? | Không. EMA không có reservoir nên cột resident bằng 0; có vector EMA và learner state riêng. |
| Tracemalloc có phải peak RSS? | Không. Nó đo traced allocations; RSS đo bộ nhớ tiến trình. RSS lấy mẫu 5ms có thể bỏ lỡ peak ngắn. |
| W2 có cho mọi tình huống speedup? | Không. Phụ thuộc K,D,tần suất predict, update và overhead instrumentation. CSV còn reportable=False, cần QA gate. |
| Hai future directions đã triển khai? | Chưa triển khai decay/class-aware selection trong lượt thử. Incremental-Sum W2 là đối chứng implementation khác với hai đề xuất đó. |
| Lab 1 tái hiện đủ 16 datasets chưa? | Chưa. Repo ghi 8/16 Batch 1, còn bộ lớn planned. Giải thích giới hạn tài nguyên/phạm vi minh bạch. |
| So code tác giả tìm thấy gì? | Theo tài liệu nhóm: diễn giải top 2.5% khi tuning, norm có/không bias +1, ngưỡng loss>1e-4 và quy ước sign(0). Đây là điểm divergence theo report nhóm, cần mở config/code tương ứng khi bị hỏi chi tiết. |
| ROP đo gì, có thể âm không? | Theo định nghĩa trong repo/paper nó đo độ dao động so với accuracy cuối. Có thể âm khi các checkpoint trước tốt hơn giá trị cuối; không tự sửa âm thành 0. |
| Có chứng minh VZ xóa đặc trưng thiểu số? | Chưa có phân tích theo từng feature. Recall giảm cùng sparsity tăng không đủ xác nhận đặc trưng cụ thể nào bị mất. |
| Sample count W3 có giữ nguyên không? | Không. Undersampling tạo 95:5/99:1 làm đổi kích thước train. Cần đối chứng cùng sample budget để tách ảnh hưởng. |
| URL công khai đã đủ chưa? | Truy cập và metric cần QA riêng theo từng link. Xem `docs/reviews/milestone3-qa.md`, không dựa vào cờ online một mình. |

## 3. Cách luyện

Một người nói toàn poster, hai người còn lại đóng vai giảng viên. Đổi vai để mọi người đều phải giải thích W1, W2 và W3. Trước khi trả lời, nói rõ giả định, đại lượng đang đo và nguồn. Nếu chưa chạy một cải tiến thì nói “đề xuất”, không suy diễn thành kết quả.

Trước workshop, cả nhóm kiểm tra cách in/treo A2 theo thông báo môn. Kế hoạch này không xác nhận lịch thi hoặc deadline Moodle hiện tại.
