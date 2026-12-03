# TV1 W1 — Review 03/12/2026

Nguồn: `../drift-online/drift_summary.csv`; raw CSV giữ nguyên. Có 450 hàng / 90 paired runs, 5 seeds, đủ grid. `grouped.csv` có mean và sample SD theo seed; `w1-run-links.csv` có 90 URL; `evidence-matrix.csv` nối W1 và strengths Lab 1 với nguồn.

Tái tạo grouped CSV, URL index, validation và hai biểu đồ từ repo root:

```powershell
.\.venv\Scripts\python.exe scripts/summarize_tv1_w1.py
```

Lệnh không train, không gửi W&B. Evidence matrix/theory là nội dung review cố định theo nguồn được ghi, cần cập nhật lại nếu dữ liệu thay đổi. `change-manifest.json` ghi hash đầu vào/đầu ra của gói bàn giao; không phải kết quả đo ML.

PNG 300 DPI, SVG giữ chữ có thể chỉnh sửa. Cần font Be Vietnam Pro từ `poster/fonts/`; style dùng script chung của nhóm. Mỗi hình tổng hợp mean ± 1 sample SD qua 5 seeds, không phải đường cong rolling hoặc CI. Figure real là drift đảo nhãn nhân tạo trên đặc trưng thật.

**Giới hạn QA:** status online và URL lấy từ CSV, chưa kiểm tra ẩn danh. ZIP nguồn thiếu config/checkpoints/metrics/indices theo từng trial online. Không suy ra số old_fraction từ ảnh có sẵn. Environment online git_dirty=true; source hashes khớp ZIP nhưng chưa tải lại artifact W&B.

Validation đã chạy: đủ grid, cùng stream hash, khớp run-index và 90 URL duy nhất; bác bỏ thử nghiệm thiếu seed, trùng khóa, sai URL và sai stream. 11 tests W1 pass. check_repository.py pass khi đọc đầy đủ source ZIP. Chưa chạy lại toàn bộ pytest trong lượt review này.
