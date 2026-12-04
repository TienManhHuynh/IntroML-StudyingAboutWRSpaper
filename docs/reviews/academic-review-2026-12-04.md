# Review học thuật và lời giải thích — 04/12/2026

**Phạm vi:** paper và tài liệu/code/số liệu tại main a8caf80. Chỉ cập nhật tài liệu và bảng QA link. Để nguyên poster, không sửa thuật toán, không chạy lại thí nghiệm. Đây là review hỗ trợ, chưa thay cho việc các thành viên đọc, đồng ý và bảo vệ sản phẩm.

## 1. Các điểm đã sửa

| Điểm | Kết luận review | Nguồn đối chiếu |
|---|---|---|
| ROP | Là trung bình oracle proxy của Base trừ accuracy phương pháp ở cùng checkpoint, không phải chênh với accuracy cuối | Paper Sec. 4/App. B.3; src/evaluation/metrics.py, relative_oracle_performance() |
| Survival | Code PAC/FSOL đếm hinge loss=0. Validity analysis dùng loss 0–1. Đúng dấu nhưng margin thiếu vẫn aggressive | Paper Secs. 2–3.2; src/wat/wat.py |
| Theorems 1–4 | Nêu đối tượng và giả định riêng, không chuyển trung bình risk thành accuracy vector trung bình | Paper Sec. 3.2, App. A; tv1-theory.md |
| Theorem 4 | Cần M_WRS/sum(pi_t) <= M_T/T ngoài regret bound và điều kiện learning bounds | Paper trước Theorem 4 và App. A.2, PDF trang 7, 19 |
| W1: 93,59% / 7,36% | Hai phương pháp cùng sau abrupt drift, không phải trước/sau drift của một phương pháp | W1 synthetic/PAC/abrupt, post_balanced_accuracy |
| W1 no-drift | WAT Standard đạt 98,85% ở nửa sau luồng control. So 98,85% với 7,36% mới là so hai kịch bản của WAT | W1 synthetic/PAC/none và abrupt |
| W3: 27,69% / 16,98% | Hai phương pháp cùng train 95:5, minority recall ở test giữ nguyên | W3 sst2/PAC/imbalance_95_5 |
| W3: (1-p)/p | Chỉ đúng trong mô hình nghiệm cố định, majority luôn passive, minority luôn có loss dương, các mẫu i.i.d. | Lập luận của nhóm, không phải định lý mới của tác giả |
| W3: tỷ lệ và cỡ mẫu | Undersampling thay cả tỷ lệ lẫn số mẫu train. Test SST2 giữ phân phối tự nhiên, không khẳng định đúng 50:50 | run_imbalance_analysis.py, build_imbalanced_stream(); CSV W3 |
| W3: VZ | Recall giảm cùng sparsity tăng chưa đủ chứng minh từng feature thiểu số bị xóa | Các metric tổng hợp hiện có, chưa có feature attribution |
| W2: reportable=False | Do runner gán cố định cả smoke/full và không đổi sau upload online; không phải một kết quả kiểm định | run_scaling_analysis.py, run_suite(), row.update() và nhánh wandb.init() |
| Mạch trình bày | Class-clustered, tuning và W2 là phần hỏi sâu/bổ sung nếu chưa có hình trong bản nhóm chốt | Luồng giải thích, không giả định bố cục trái/phải của poster hiện tại |
| Phân công | Nguyên bàn giao phần Theory/W1 và tổng hợp, không tự nhận làm cả poster | Chỉ dẫn mới của người dùng; milestone3-remaining-tasks.md |

## 2. Câu ROP nên dùng khi trả lời

ROP = mean_t(max_{s<=t} accuracy_base(s) − accuracy_method(t)).

Oracle proxy lấy accuracy tốt nhất của Base đã thấy đến checkpoint đang xét. Lấy trung bình chênh lệch trên cùng grid checkpoint. ROP âm có thể xuất hiện khi phương pháp vượt oracle proxy; không cắt âm về 0. Vì chỉ log khoảng 200 checkpoint, đây là proxy theo độ phân giải của grid, không phải đã biết mọi trạng thái giữa hai checkpoint. Không gọi ROP là accuracy cuối hoặc phần trăm tăng so với paper.

## 3. Bốn điểm divergence Lab 1 để hỏi chéo

Các điểm này lấy từ đối chiếu đã được nhóm lưu, không phải lượt này vừa chạy lại code tác giả. Lượt này đọc source/CSV/tài liệu nhóm để chuẩn hóa lời giải thích, không gán nguyên nhân định lượng riêng cho từng điểm nếu chưa có đối chứng cô lập.

| Điểm | Hai quy ước cần phân biệt | Vì sao ảnh hưởng được? |
|---|---|---|
| Tuning | Chọn top 2.5% theo rank/ceil so với nằm trong biên top_acc−0.025 | Tập cấu hình đủ điều kiện có thể khác, nên Base được chọn khác |
| Bias/norm | Norm có hoặc không tính tọa độ bias +1 khi dùng đặc trưng bias | Đổi mẫu số bước PA-II và độ lớn cập nhật; cần nói đúng cấu hình đang so |
| Ngưỡng loss | loss>0 so với loss>1e−4 | Những loss rất nhỏ có thể cập nhật hoặc bị bỏ qua, làm khác snapshot/survival |
| Tie prediction | sign(0)=0 so với score=0 trả +1 | Đổi nhãn tại điểm hòa, đặc biệt lúc trọng số khởi tạo bằng 0 |

Nguồn nhóm: docs/tv3-progress.md, docs/tv3-tasks.md, results/batch1/reference_comparison.csv và results/reference/author_batch1_means.csv. CSV comparison có cả unmatched; không báo toàn bộ cặp đã khớp hoặc mọi độ lệch đều được giải thích xong.

## 4. Kiểm tra link và trạng thái bằng chứng

README có **31 URL run trực tiếp duy nhất**, đều tìm thấy trong run-index của repo. Chỉ **3/31** trùng các run đã có lịch sử mở không đăng nhập ngày 03/12; **28/31** không có kiểm tra đó trong bảng lịch sử. Đây không phải kiểm tra mới trong trình duyệt và không phải QA toàn bộ 800 runs. Bảng [readme-link-qa.csv](../../results/lab2/milestone3-review/readme-link-qa.csv) giữ riêng đối chiếu local, lịch sử truy cập và cột pending về metric của claim.

Bảng 40 link của bản tham khảo riêng vẫn giữ lịch sử 37 đã xem, 3 chưa xác nhận. Không sửa status thành pass, không coi source có URL là đã xem được khi chưa đăng nhập. Công việc còn lại thuộc review của Mạnh/nhóm theo phân công.

## 5. Trạng thái bàn giao

Đã chuẩn hóa nội dung, câu hỏi và lời giải thích có nguồn. Chưa có xác nhận review của Nguyên/Tùng/Mạnh, chưa chốt hai trục hoặc ghi nhận nói thử, chưa kiểm tra PowerPoint trên máy nộp, chưa đụng poster, chưa push lần cập nhật này và chưa nộp Moodle. Các bước người thật cần làm được ghi trong [việc còn lại](../milestone3-remaining-tasks.md).
