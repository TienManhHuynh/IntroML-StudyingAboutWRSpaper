# Milestone 3 — QA tài liệu và việc còn chờ nhóm review

**Cập nhật:** 04/12/2026. **Nền đối chiếu:** origin/main a8caf80. Gói tổng hợp trước đã lên repo tại commit đó. Lượt này chỉ sửa tài liệu và lập danh sách QA link README, không sửa code/số liệu gốc, không chạy lại thí nghiệm và để nguyên poster.

**Poster:** các bản AI/phác thảo giữ riêng chỉ để tham khảo. Nguyên không nhận hoàn thiện poster thay cả nhóm. W1 + W3 là đề xuất chờ nhóm chốt, W2 được trình bày ở README. Không coi thông số hoặc kiểm tra lịch sử của một bản riêng là nghiệm thu poster trong repo.

## 1. Phần đã xử lý trong lượt 04/12

| Việc | Kết quả cụ thể |
|---|---|
| Đối chiếu main | Đã fetch origin/main a8caf80, thấy phần tài liệu/tổng hợp đã được push; poster giữ nguyên |
| Lời giải thích | Đã sửa ROP, phân biệt hinge/0–1 survival, thêm điều kiện Theorems 1–4, đọc đúng phép so sánh W1/W3 và recovery censored |
| Phân công | Đã ghi rõ phần Nguyên/Tùng/Mạnh và việc cả nhóm cùng review; phác thảo AI không phải poster hoàn chỉnh của Nguyên |
| W2 reportable | Đã thấy runner gán False cố định cho cả smoke/full. Giữ raw CSV; công khai nguyên nhân trong W2 và README |
| QA link README | Đã liệt kê 31 run URLs trực tiếp duy nhất, 31/31 có trong run-index. 3 có lịch sử mở không đăng nhập ngày 03/12; 28 chưa có. Không có kiểm tra trình duyệt mới |
| Review học thuật | Có academic-review-2026-12-04.md với nguồn, các lỗi diễn giải và phần đối chiếu code tác giả cần biết |
| Poster và Google Docs | Để nguyên; chưa có chỉnh sửa, gửi tin nhắn hoặc thao tác nộp |

### Kiểm tra kỹ thuật của lượt 04/12

- check_repository.py đạt. Đây là kiểm tra khung, không xác nhận tái hiện đủ 16 datasets.
- pytest: 74 passed, 4 subtests passed, 2 cảnh báo fork/multithreading từ Python 3.12. Môi trường review bổ sung dependency vào thư mục tạm, không đổi pyproject/lockfile hoặc môi trường chạy thí nghiệm của nhóm.
- Gọi lại các hàm validate()/audit() ở chế độ chỉ đọc: W1 450 hàng/90 runs, W2 550 hàng/550 runs, W3 imbalance 400 hàng/80 runs và tuning 80 hàng/80 runs. Không gọi main(), không vẽ lại hoặc ghi đè CSV.
- Link tương đối trong 11 tài liệu cập nhật đều có đích; lời nói chính có khoảng 612 từ theo khoảng trắng, chưa phải đo thời gian nói thật.
- Diff chỉ gồm tài liệu và CSV QA link README mới. Không sửa poster/, src/, experiments/, scripts/, tests/, configs/, figures/, papers/ hoặc slides/. Không thay raw measurements.
- git diff --check đạt. Chưa có commit/push của lượt 04/12; chưa kiểm tra CI của commit sẽ nộp.

## 2. Lịch sử kiểm tra gói tổng hợp ngày 03/12

- W1: đủ 450 hàng /90 paired runs, 5 seeds 42–46, cùng stream hash giữa methods/learners và khớp URL/primary metric với run-index. Không dùng smoke.
- W2: đủ 550 hàng/550 URLs, đúng workloads/intervals/K/seeds, 110 nhóm; resident bytes khớp 8mD. Cả 550 cờ reportable=False được giữ nguyên.
- W3: đúng 400 hàng imbalance (80 paired runs) +80 hàng tuning (80 runs); 5 seeds mỗi nhóm, cùng stream trong từng trial và delta đúng hiệu số.
- `python -m pytest -q`: **74 passed, 4 subtests passed**. Có warning từ dependency pytest/anyio và fork trên môi trường Linux, không có failed tests. Môi trường review Python 3.12 khác Windows/Python 3.11.9 chạy thí nghiệm; không coi đây là chạy lại kết quả ML.
- `check_repository.py`: đạt sau khi dùng đầy đủ thư mục source. Scaffold check không xác nhận reproduction đủ 16 datasets.
Các mục PowerPoint/PDF dưới đây chỉ là kiểm tra lịch sử của bản AI/phác thảo riêng ngày 03/12. Không áp vào poster đang có trên main và không phải xác nhận nhóm đã nhận bản này làm sản phẩm chính thức. Hiện để nguyên mọi poster.

- File PowerPoint: package/layout/font-grid/native chart/workbook checks đạt; 1 slide **15120000 × 21384000 EMU**, tương đương **420 × 594 mm**. Các shape text dùng Be Vietnam Pro; cỡ chữ thuộc lưới 0,5pt.
- Đã đọc và so **12 mean values trong 2 native chart caches** với CSV (sai khác <1e-8 điểm phần trăm do làm tròn độ chính xác Excel). **8 ô mean±SD** trong hai bảng khớp số hiển thị nguồn.
- Hai chart có embedded `.xlsx` gồm dữ liệu/sources, không phải ảnh. Bảng giữ mean ± SD; cột vẽ mean và không có error bars, caption phân biệt rõ.
- PDF: 1 trang **420 × 594 mm**, Unicode tiếng Việt đúng, fonts embedded, 41 hyperlinks (40 run URLs + paper). Đã render từ bản PPTX xuất cuối, kiểm tra toàn trang và preview 96 DPI.
- Có thể đọc 3 strengths, 2 limitations và 2 directions; không sao chép hình paper. Câu chữ do nhóm retell; không dùng ảnh/sơ đồ paper. Trích dẫn [1] IEEE + [2] nguồn nhóm ở chân poster.

## 3. QA W&B thực tế và giới hạn

**Theo ghi nhận review 03/12, đã mở trực tiếp 37/40 run links của bản tham khảo riêng trong cloud browser chưa đăng nhập, thấy trạng thái Finished và đọc Summary metrics.** Có nút Log in hiện trên giao diện, không nhập credential. Nhiều giá trị đọc trực tiếp (Lab 1 final_accuracy, W1 post_balanced_accuracy, W3 minority recall/BA) khớp CSV ở độ chính xác hiển thị. Đây là kiểm tra các run đã chọn cho poster, không phải toàn bộ 800 runs hoặc mọi link trong README.

Danh sách từng run: [poster-link-qa.csv](../../results/lab2/milestone3-review/poster-link-qa.csv). Không khẳng định dùng cửa sổ Incognito trên máy Windows của nhóm hoặc kiểm tra mọi trường config. Một run FSOL và một run W3 từng có Application Error, mở được sau một lần refresh.

**Ba link W3 còn chờ:**

- Run `1vdlel4m` (seed 44): lỗi điều hướng HTTP, sau đó browser URL policy không cho quan sát trang lỗi.
- Run `8qispjuc` (seed 45): chưa tiếp tục kiểm tra sau lỗi trên.
- Run `1fnlbr2k` (seed 46): chưa tiếp tục kiểm tra sau lỗi trên.

Cả ba URL lấy nguyên từ source CSV, không sửa host hoặc ID. Cần người review mở đúng link trong poster/CSV và so metric trước khi gọi QA 100% đạt. Các số mean/SD vẫn tính đủ 5 seeds từ CSV, không bỏ 3 seeds chưa mở web.

Run W1 mẫu `30ghzp79` còn cho thấy config online: K=64, C_err=1, eta=1, lambda=0.5, samples=6000, dimensions=20, window=100, every=50, threshold=0.8, sustain=100, recovery_metric=balanced_accuracy; có artifact `drift-evidence-30ghzp79:v0`. Chưa tải và hash đối chiếu mọi file artifact của toàn bộ runs. Environment W1 git_dirty=true; source checksums trong ZIP khớp các entry được lưu.

## 4. Việc còn cần người phụ trách xác nhận

1. **Review nội dung:** Nguyên đọc Theory/W1, Tùng đọc phương pháp/W2, Mạnh đọc W3/nguồn số. Chưa ký duyệt hoặc giả lập sự đồng ý của các thành viên.
2. **Lựa chọn và chia phần poster:** cả nhóm chốt hai trục, chia phần nội dung và người ghép. Hiện để nguyên poster theo chỉ dẫn người dùng.
3. **QA W&B:** ba link của bản tham khảo còn chờ; các URL trực tiếp trong README cần mở và so claim/metric/config. Dùng [bảng README](../../results/lab2/milestone3-review/readme-link-qa.csv), không đánh dấu pass chỉ từ run-index.
4. **W2:** nguồn gốc reportable=False đã giải thích được; việc duyệt dữ liệu/config/public access vẫn độc lập. Không đổi raw flag hoặc chạy lại chỉ để có cờ xanh.
5. **Nói thử:** sau khi nhóm có bố cục và hình đúng nội dung, mỗi người nói khoảng năm phút và hỏi chéo trước khi khóa bản nộp. Chưa ghi nhận đã luyện.
6. **Kỹ thuật và nộp:** người phụ trách kiểm tra PowerPoint/font/PDF trên máy nộp, CI của commit thực tế và Moodle; tải lại bản đã nộp. Những bước đó chưa làm trong lượt này.

Phân công chi tiết: [milestone3-remaining-tasks.md](../milestone3-remaining-tasks.md). Lời giải thích: [poster-workshop.md](../poster-workshop.md). Review: [academic-review-2026-12-04.md](academic-review-2026-12-04.md).

Không đánh dấu các bước cần người thật hoàn tất chỉ vì có tài liệu, một phác thảo hoặc kết quả unit tests.
