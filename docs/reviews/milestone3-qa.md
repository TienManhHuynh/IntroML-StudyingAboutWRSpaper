> **Phạm vi cập nhật:** Chỉ đưa tài liệu và bằng chứng tổng hợp lên repo. Poster W1+W3 và PDF mới được giữ riêng để review, chưa cập nhật lên GitHub. Các kiểm tra poster được nhắc dưới đây áp dụng cho bản giữ riêng; poster trong repo vẫn là bản nháp cũ.

# Milestone 3 — QA và bàn giao để Mạnh review

**Ngày:** 03/12/2026. **Nguồn:** ZIP `IntroML-StudyingAboutWRSpaper (2).zip` do Nguyên cung cấp, cộng gói TV1 đã tạo trước đó. Không xác nhận ZIP đồng nhất với main mới nhất. Đây là review và gói thay đổi, chưa push GitHub hoặc nộp Moodle.

## 1. Phạm vi đã làm cho cả 3 thành viên

| Việc trong Docs | Trạng thái cụ thể |
|---|---|
| Chọn trục poster | Đã dùng W1 + W3 trong bản review. W2 trình bày đầy đủ trong README. Mạnh/nhóm vẫn cần xác nhận lựa chọn trước nộp. |
| Evidence matrix | Đã có 302 claim/config rows, theory, experiment, metric/value, 5 URLs, hướng phát triển và giới hạn. Không coi 302 rows là 302 thí nghiệm độc lập. |
| TV1 theory và W1 | Đã cập nhật mean ± sample SD 5 seeds, URL mapping, 2 hình 300 DPI/SVG, chữ ghép poster và câu hỏi. |
| TV2/W2 và kế hoạch | Đã bổ sung số liệu 550 records/110 nhóm, 5 URLs/nhóm, 2 hình cùng style; giữ reportable=False và giải thích. |
| TV3/W3 | Đã tái tính 400+80 rows, 5 seeds/group, chỉnh các nhận định vượt bằng chứng, bổ sung giới hạn train sample count và survival hình học. |
| README | Đã tách mapping Lab 1/Lab 2, thêm đầy đủ W2 ngoài poster và nguồn/biểu đồ, trạng thái review. |
| Poster | Đã ghép `poster/poster_a2.pptx`: đúng 1 slide A2 dọc, 2 native charts và 2 native tables, văn bản/sơ đồ editable, 3 strengths, W1/W3 và 2 directions. Không có nhãn DRAFT trên slide. Chưa là xác nhận đủ điều kiện nộp. |
| Proof PDF | Đã xuất `poster/poster_a2_proof.pdf`, 1 trang A2; Be Vietnam Pro embedded/subset; đã render và đọc toàn trang. |
| Chuẩn bị workshop | Đã có `docs/poster-workshop.md`: luồng khoảng 5 phút, script và hơn 30 câu hỏi cả ba phần. Chưa có nghĩa các thành viên đã tập/hiểu bài. |

## 2. Kiểm tra đã chạy

- W1: đủ 450 hàng /90 paired runs, 5 seeds 42–46, cùng stream hash giữa methods/learners và khớp URL/primary metric với run-index. Không dùng smoke.
- W2: đủ 550 hàng/550 URLs, đúng workloads/intervals/K/seeds, 110 nhóm; resident bytes khớp 8mD. Cả 550 cờ reportable=False được giữ nguyên.
- W3: đúng 400 hàng imbalance (80 paired runs) +80 hàng tuning (80 runs); 5 seeds mỗi nhóm, cùng stream trong từng trial và delta đúng hiệu số.
- `python -m pytest -q`: **74 passed, 4 subtests passed**. Có warning từ dependency pytest/anyio và fork trên môi trường Linux, không có failed tests. Môi trường review Python 3.12 khác Windows/Python 3.11.9 chạy thí nghiệm; không coi đây là chạy lại kết quả ML.
- `check_repository.py`: đạt sau khi dùng đầy đủ thư mục source. Scaffold check không xác nhận reproduction đủ 16 datasets.
- File PowerPoint: package/layout/font-grid/native chart/workbook checks đạt; 1 slide **15120000 × 21384000 EMU**, tương đương **420 × 594 mm**. Các shape text dùng Be Vietnam Pro; cỡ chữ thuộc lưới 0,5pt.
- Đã đọc và so **12 mean values trong 2 native chart caches** với CSV (sai khác <1e-8 điểm phần trăm do làm tròn độ chính xác Excel). **8 ô mean±SD** trong hai bảng khớp số hiển thị nguồn.
- Hai chart có embedded `.xlsx` gồm dữ liệu/sources, không phải ảnh. Bảng giữ mean ± SD; cột vẽ mean và không có error bars, caption phân biệt rõ.
- PDF: 1 trang **420 × 594 mm**, Unicode tiếng Việt đúng, fonts embedded, 41 hyperlinks (40 run URLs + paper). Đã render từ bản PPTX xuất cuối, kiểm tra toàn trang và preview 96 DPI.
- Có thể đọc 3 strengths, 2 limitations và 2 directions; không sao chép hình paper. Câu chữ do nhóm retell; không dùng ảnh/sơ đồ paper. Trích dẫn [1] IEEE + [2] nguồn nhóm ở chân poster.

## 3. QA W&B thực tế và giới hạn

**Đã mở trực tiếp 37/40 run links có trên poster trong cloud browser chưa đăng nhập, thấy trạng thái Finished và đọc Summary metrics.** Có nút Log in hiện trên giao diện, không nhập credential. Nhiều giá trị đọc trực tiếp (Lab 1 final_accuracy, W1 post_balanced_accuracy, W3 minority recall/BA) khớp CSV ở độ chính xác hiển thị. Đây là kiểm tra các run đã chọn cho poster, không phải toàn bộ 800 runs hoặc mọi link trong README.

Danh sách từng run: [poster-link-qa.csv](../../results/lab2/milestone3-review/poster-link-qa.csv). Không khẳng định dùng cửa sổ Incognito trên máy Windows của nhóm hoặc kiểm tra mọi trường config. Một run FSOL và một run W3 từng có Application Error, mở được sau một lần refresh.

**Ba link W3 còn chờ:**

- Run `1vdlel4m` (seed 44): lỗi điều hướng HTTP, sau đó browser URL policy không cho quan sát trang lỗi.
- Run `8qispjuc` (seed 45): chưa tiếp tục kiểm tra sau lỗi trên.
- Run `1fnlbr2k` (seed 46): chưa tiếp tục kiểm tra sau lỗi trên.

Cả ba URL lấy nguyên từ source CSV, không sửa host hoặc ID. Cần người review mở đúng link trong poster/CSV và so metric trước khi gọi QA 100% đạt. Các số mean/SD vẫn tính đủ 5 seeds từ CSV, không bỏ 3 seeds chưa mở web.

Run W1 mẫu `30ghzp79` còn cho thấy config online: K=64, C_err=1, eta=1, lambda=0.5, samples=6000, dimensions=20, window=100, every=50, threshold=0.8, sustain=100, recovery_metric=balanced_accuracy; có artifact `drift-evidence-30ghzp79:v0`. Chưa tải và hash đối chiếu mọi file artifact của toàn bộ runs. Environment W1 git_dirty=true; source checksums trong ZIP khớp các entry được lưu.

## 4. Gate còn mở trước khi nộp

1. **Mạnh review nội dung và xác nhận W1 + W3.** Đây là bản đề xuất hoàn chỉnh để review, không giả lập xác nhận của thành viên.
2. **W&B:** mở 3 run links còn lại, kiểm tra mọi link README dùng trực tiếp, cấu hình/artifacts và đóng gate reportable=False của W2. Không sửa CSV raw chỉ để cờ xanh.
3. **PowerPoint trên máy nộp:** font Be Vietnam Pro chưa nhúng vào PPTX. Cài fonts trong `poster/fonts/` rồi mở Slide Show, kiểm tra bảng/chart, link và font. PDF proof đã embedded font nhưng không thay bước kiểm tra PPTX trong Microsoft PowerPoint.
4. **Git:** chép/merge gói sau khi so với main mới nhất, chạy checks tại máy người dùng, commit/push đúng diff. Không có push trong lượt này.
5. **Moodle:** người đại diện xác nhận đúng checkpoint/deadline, upload PPTX, kèm repo theo yêu cầu, tải ngược file đã nộp và mở lại. Chưa thao tác Moodle hoặc gửi tin nhắn cho nhóm.
6. **Workshop:** cả ba người luyện nói và hỏi chéo, đối chiếu yêu cầu in/treo poster theo thông báo môn. Script soạn xong không thay cho luyện thật.

Không đánh dấu các gate này hoàn tất chỉ vì có file poster hoặc CI pass.
